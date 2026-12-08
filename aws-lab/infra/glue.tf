locals {
  glue_database_name = "mercadofacil_gold_6325065"
  glue_job_name      = "mercadofacil-etl-silver-gold"
  glue_crawler_name  = "mercadofacil-gold-crawler"
  script_s3_path     = "s3://${terraform_data.s3_bucket.output}/jobs/etl_silver_gold.py"
}

resource "aws_glue_catalog_database" "mercadofacil_db" {
  name = local.glue_database_name
}

resource "aws_glue_job" "etl_silver_gold" {
  name              = local.glue_job_name
  role_arn          = var.labrole_arn
  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = 2
  max_retries       = 0
  timeout           = 30

  command {
    name            = "glueetl"
    script_location = local.script_s3_path
    python_version  = "3"
  }

  default_arguments = {
    "--job-language"      = "python"
    "--enable-metrics"    = "true"
    "--input-events"      = "s3://${terraform_data.s3_bucket.output}/raw/events.jsonl"
    "--input-products"    = "s3://${terraform_data.s3_bucket.output}/raw/products.json"
    "--output-silver"     = "s3://${terraform_data.s3_bucket.output}/silver"
    "--output-quarantine" = "s3://${terraform_data.s3_bucket.output}/quarentena"
    "--output-gold"       = "s3://${terraform_data.s3_bucket.output}/gold"
  }

  depends_on = [terraform_data.etl_script_upload]
}

resource "aws_glue_crawler" "gold_crawler" {
  name          = local.glue_crawler_name
  role          = var.labrole_arn
  database_name = aws_glue_catalog_database.mercadofacil_db.name

  s3_target {
    path = "s3://${terraform_data.s3_bucket.output}/gold/receita_por_categoria"
  }

  s3_target {
    path = "s3://${terraform_data.s3_bucket.output}/gold/conversao_produto_categoria"
  }

  depends_on = [aws_glue_catalog_database.mercadofacil_db]
}

resource "aws_athena_workgroup" "mercadofacil_wg" {
  name          = "mercadofacil-wg"
  force_destroy = true

  configuration {
    result_configuration {
      output_location = "s3://${terraform_data.s3_bucket.output}/athena-results/"
    }
  }

  depends_on = [terraform_data.s3_bucket]
}