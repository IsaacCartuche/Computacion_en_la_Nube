from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import EC2
from diagrams.aws.database import RDS
from diagrams.aws.network import APIGateway, CloudFront, Route53, ALB
from diagrams.aws.storage import S3
from diagrams.aws.security import SecretsManager
from diagrams.aws.management import Cloudwatch
from diagrams.onprem.client import Users
from diagrams.aws.integration import SNS

with Diagram("Opcion 3 - Arquitectura con EC2 y Auto Scaling (AWS)", show=False, direction="TB"):
    users = Users("Usuarios (FrontEnd Astro, App Mobile)")
    route53 = Route53("DNS")
    amplify = CloudFront("AWS Amplify Hosting\nFrontEnd Astro SSR")

    with Cluster("Capa de Balanceo"):
        alb = ALB("Application Load Balancer\nTLS + enrutamiento por path")

    with Cluster("Microservicios Backend (EC2 + Docker)"):
        auth = EC2("auth-service\n(t3.medium)")
        exped = EC2("exped-service\n(t3.medium)")
        diagnostico = EC2("diagnostico-service\n(t3.large)")
        supplier = EC2("supplier-service\n(t3.small)")
        sender = EC2("sender-service\n(t3.micro)")

    with Cluster("Capa de Datos (RDS PostgreSQL)"):
        db_auth = RDS("auth-db")
        db_exped = RDS("exped-db")
        db_diag = RDS("diagnostico-db\n(PostGIS)")
        db_supplier = RDS("supplier-db")

    storage = S3("Amazon S3\nDocumentos y GeoTIFF/COG")
    secrets = SecretsManager("AWS Secrets Manager\nClaves y credenciales")
    monitoring = Cloudwatch("Amazon CloudWatch\nAgente en EC2 + métricas")

    users >> route53 >> amplify
    users >> route53 >> alb
    alb >> [auth, exped, diagnostico, supplier, sender]

    [auth, exped, diagnostico, supplier, sender] >> secrets
    auth >> db_auth
    exped >> db_exped
    diagnostico >> db_diag
    supplier >> db_supplier
    [auth, exped, diagnostico, supplier, sender] >> storage
    [auth, exped, diagnostico, supplier, sender, alb, amplify] >> monitoring
