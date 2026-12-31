from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import Lambda
from diagrams.aws.database import Aurora
from diagrams.aws.network import APIGateway, CloudFront, Route53
from diagrams.aws.storage import S3
from diagrams.aws.security import SecretsManager
from diagrams.aws.management import Cloudwatch
from diagrams.onprem.client import Users
from diagrams.aws.integration import SNS

with Diagram("Opcion 1 - Arquitectura Totalmente Serverless (AWS)", show=False, direction="TB"):
    users = Users("Usuarios (FrontEnd Astro, App Mobile)")
    route53 = Route53("DNS")
    amplify = CloudFront("AWS Amplify Hosting\nFrontEnd Astro SSR + BFF")

    with Cluster("Capa de API"):
        api_gw = APIGateway("Amazon API Gateway\nHTTP API")

    with Cluster("Microservicios Backend (Lambda)"):
        auth = Lambda("auth-service")
        exped = Lambda("exped-service")
        diagnostico = Lambda("diagnostico-service")
        supplier = Lambda("supplier-service")
        sender = Lambda("sender-service")

    with Cluster("Capa de Datos (Aurora Serverless v2)"):
        db_auth = Aurora("auth-db")
        db_exped = Aurora("exped-db")
        db_diag = Aurora("diagnostico-db\n(PostGIS)")
        db_supplier = Aurora("supplier-db")

    storage = S3("Amazon S3\nDocumentos y GeoTIFF/COG")
    secrets = SecretsManager("AWS Secrets Manager\nClaves y credenciales")
    monitoring = Cloudwatch("Amazon CloudWatch\nLogs, métricas y alarmas")

    users >> route53 >> amplify >> api_gw
    api_gw >> [auth, exped, diagnostico, supplier, sender]

    [auth, exped, diagnostico, supplier, sender] >> secrets
    auth >> db_auth
    exped >> db_exped
    diagnostico >> db_diag
    supplier >> db_supplier
    [auth, exped, diagnostico, supplier, sender] >> storage
    [auth, exped, diagnostico, supplier, sender, api_gw, amplify] >> monitoring
