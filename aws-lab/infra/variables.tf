variable "labrole_arn" {
  description = "ARN da LabRole existente no AWS Academy Learner Lab"
  type        = string

  validation {
    condition     = can(regex("^arn:aws(-[a-z]+)*:iam::[0-9]{12}:role/.+$", var.labrole_arn))
    error_message = "labrole_arn deve ser um ARN valido de role IAM da AWS."
  }
}

variable "bucket_nome" {
  description = "Nome do bucket S3 privado do projeto"
  type        = string

  validation {
    condition     = length(var.bucket_nome) >= 3 && length(var.bucket_nome) <= 63 && can(regex("^[a-z0-9][a-z0-9.-]*[a-z0-9]$", var.bucket_nome)) && !can(regex("\\.\\.", var.bucket_nome))
    error_message = "bucket_nome deve ter entre 3 e 63 caracteres, letras minusculas, numeros, hifens ou pontos, sem pontos consecutivos."
  }
}

variable "tags" {
  description = "Tags padrao aplicadas aos recursos"
  type        = map(string)
  default = {
    Projeto = "mercadofacil-bigdata"
    Curso   = "unifaat-6325065"
  }
}