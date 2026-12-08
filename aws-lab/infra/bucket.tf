resource "terraform_data" "s3_bucket" {
  input = var.bucket_nome

  provisioner "local-exec" {
    interpreter = ["bash", "-c"]
    command     = <<-EOT
      set -euo pipefail
      BUCKET="${self.input}"
      if aws s3api head-bucket --bucket "$BUCKET" 2>/dev/null; then
        echo "Bucket $BUCKET ja existe"
      else
        aws s3api create-bucket --bucket "$BUCKET" --region us-east-1
      fi
      aws s3api put-public-access-block \
        --bucket "$BUCKET" \
        --public-access-block-configuration "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"
    EOT
  }

  provisioner "local-exec" {
    when        = destroy
    interpreter = ["bash", "-c"]
    command     = <<-EOT
      set -euo pipefail
      BUCKET="${self.output}"
      if aws s3api head-bucket --bucket "$BUCKET" 2>/dev/null; then
        aws s3 rb "s3://$BUCKET" --force
      else
        echo "Bucket $BUCKET ja nao existe"
      fi
    EOT
  }
}

resource "terraform_data" "etl_script_upload" {
  depends_on = [terraform_data.s3_bucket]

  triggers_replace = [
    filemd5("${path.module}/../job/etl_silver_gold.py"),
    terraform_data.s3_bucket.output,
  ]

  input = {
    bucket = terraform_data.s3_bucket.output
    script = abspath("${path.module}/../job/etl_silver_gold.py")
  }

  provisioner "local-exec" {
    interpreter = ["bash", "-c"]
    command     = <<-EOT
      set -euo pipefail
      aws s3 cp "${self.input.script}" "s3://${self.input.bucket}/jobs/etl_silver_gold.py"
    EOT
  }
}
