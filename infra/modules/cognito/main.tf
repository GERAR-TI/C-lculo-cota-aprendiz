# Um único User Pool compartilhado por todas as empresas (multi-tenant via
# schema único + RLS no banco, não um pool por empresa) — ver
# .claude/docs/estrutura-pastas.md.
resource "aws_cognito_user_pool" "principal" {
  name = "${var.projeto}-${var.ambiente}"

  username_attributes     = ["email"]
  auto_verified_attributes = ["email"]

  password_policy {
    minimum_length    = 12
    require_lowercase = true
    require_uppercase = true
    require_numbers   = true
    require_symbols   = false
  }

  schema {
    name                = "tenant_id"
    attribute_data_type = "String"
    mutable             = true
    string_attribute_constraints {
      max_length = 36
      min_length = 0
    }
  }

  schema {
    name                = "role"
    attribute_data_type = "String"
    mutable             = true
    string_attribute_constraints {
      max_length = 20
      min_length = 0
    }
  }

  # Convite é sempre feito pelo admin da empresa/plataforma (AdminCreateUser),
  # nunca autocadastro público.
  admin_create_user_config {
    allow_admin_create_user_only = true
  }
}

resource "aws_cognito_user_pool_client" "frontend" {
  name         = "${var.projeto}-${var.ambiente}-frontend"
  user_pool_id = aws_cognito_user_pool.principal.id

  # Cliente público (SPA) — sem client secret.
  generate_secret = false

  explicit_auth_flows = [
    "ALLOW_USER_PASSWORD_AUTH",
    "ALLOW_REFRESH_TOKEN_AUTH",
    "ALLOW_USER_SRP_AUTH",
  ]

  access_token_validity  = 1
  id_token_validity      = 1
  refresh_token_validity = 30
  token_validity_units {
    access_token  = "hours"
    id_token      = "hours"
    refresh_token = "days"
  }
}
