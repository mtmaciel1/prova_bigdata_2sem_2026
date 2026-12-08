output "bucket_nome" {
  description = "Nome do bucket S3 criado"
  value       = terraform_data.s3_bucket.output
}

output "glue_database_name" {
  description = "Nome do banco de dados no Glue Catalog"
  value       = aws_glue_catalog_database.mercadofacil_db.name
}

output "glue_job_name" {
  description = "Nome do job AWS Glue"
  value       = aws_glue_job.etl_silver_gold.name
}

output "glue_crawler_name" {
  description = "Nome do crawler AWS Glue para a camada gold"
  value       = aws_glue_crawler.gold_crawler.name
}