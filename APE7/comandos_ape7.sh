#!/bin/bash
# =============================================================================
# APE 7 - Manejo de recursos en la nube AWS (S3, EBS, EFS)
# Ejecutar en sandbox AWS propio, todo se crea desde cero. No depende del APE 6.
# Requiere: awscli. En la instancia EC2 del sandbox: lsblk, mkfs.ext4, mount, root.
# =============================================================================

set -euo pipefail

REGION="us-east-1"
AZ="us-east-1a"
BUCKET_NAME="ape7-isaac-$(date +%s)"
EBS_VOLUME_NAME="ape7-ebs-vol"
SNAPSHOT_DESC="APE7 snapshot volumen EBS sandbox"

export AWS_DEFAULT_REGION="$REGION"

echo "=== 0. Verificar identidad y región ==="
aws sts get-caller-identity
echo "Region: $REGION"

echo "============================================================"
echo "ACTIVIDAD 1 - Amazon S3 (almacenamiento de objetos)"
echo "============================================================"

echo "1.1 Crear bucket S3"
aws s3 mb "s3://$BUCKET_NAME"

echo "1.2 Cargar objetos de prueba"
echo "contenido-objeto-1" > /tmp/ape7-obj1.txt
echo "contenido-objeto-2" > /tmp/ape7-obj2.txt
aws s3 cp /tmp/ape7-obj1.txt "s3://$BUCKET_NAME/obj1.txt"
aws s3 cp /tmp/ape7-obj2.txt "s3://$BUCKET_NAME/obj2.txt"

echo "1.3 Habilitar versionado en el bucket"
aws s3api put-bucket-versioning \
    --bucket "$BUCKET_NAME" \
    --versioning-configuration Status=Enabled

echo "1.4 Crear archivo de regla de ciclo de vida"
cat > lifecycle.json <<'EOF'
{
  "Rules": [
    {
      "ID": "ape7-lifecycle",
      "Status": "Enabled",
      "Filter": { "Prefix": "" },
      "Transitions": [
        { "Days": 30, "StorageClass": "GLACIER" }
      ],
      "Expiration": { "Days": 365 }
    }
  ]
}
EOF

echo "1.5 Aplicar regla de ciclo de vida"
aws s3api put-bucket-lifecycle-configuration \
    --bucket "$BUCKET_NAME" \
    --lifecycle-configuration file://lifecycle.json

echo "1.6 Listar objetos y versiones (evidencia de versionado)"
aws s3api list-object-versions --bucket "$BUCKET_NAME"

echo "============================================================"
echo "ACTIVIDAD 2 - Amazon EBS (bloques)"
echo "============================================================"

echo "2.1 Crear volumen EBS de 10 GiB en $AZ"
VOLUME_ID=$(aws ec2 create-volume \
    --size 10 \
    --availability-zone "$AZ" \
    --volume-type gp3 \
    --tag-specifications "ResourceType=volume,Tags=[{Key=Name,Value=$EBS_VOLUME_NAME},{Key=APE,Value=7},{Key=Origen,Value=sandbox}]" \
    --query 'VolumeId' --output text)
echo "Volumen EBS creado: $VOLUME_ID"

echo "2.2 Esperar disponible"
aws ec2 wait volume-available --volume-ids "$VOLUME_ID"

echo ""
echo "=== PARA ADJUNTAR AL INSTANCIA EC2 DEL SANDBOX ==="
echo "Opcion A: Si ya tienes una instancia EC2 en el sandbox, edita INSTANCE_ID abajo."
echo "Opcion B: El script puede lanzar una instancia t2.micro Amazon Linux 2023 automaticamente."
echo ""

# Opción: lanzar instancia propia del sandbox si no se especifica una existente
SANDBOX_INSTANCE_ID="${SANDBOX_INSTANCE_ID:-}"

if [ -z "$SANDBOX_INSTANCE_ID" ]; then
    echo "2.3 No se indico SANDBOX_INSTANCE_ID. Lanzando instancia t2.micro en el sandbox..."
    KEY_NAME="${KEY_NAME:-ape7-sandbox-key}"
    # Crear par de claves si no existe (opcional, comentar si ya tienes uno)
    # aws ec2 create-key-pair --key-name "$KEY_NAME" --query 'KeyMaterial' --output text > ~/$KEY_NAME.pem 2>/dev/null || true
    # chmod 400 ~/$KEY_NAME.pem 2>/dev/null || true

    RUN_INSTANCES=$(aws ec2 run-instances \
        --image-id ami-0c55b159cbfafe1f0 \
        --count 1 \
        --instance-type t2.micro \
        --key-name "$KEY_NAME" \
        --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=ape7-sandbox-instance}]" \
        --query 'Instances[0].InstanceId' --output text 2>/dev/null || echo "")

    if [ -n "$RUN_INSTANCES" ] && [ "$RUN_INSTANCES" != "" ]; then
        SANDBOX_INSTANCE_ID="$RUN_INSTANCES"
        echo "Instancia lanzada: $SANDBOX_INSTANCE_ID"
        aws ec2 wait instance-running --instance-ids "$SANDBOX_INSTANCE_ID"
    else
        echo "No se pudo lanzar instancia automaticamente (posiblemente sin key pair o sin permisos EC2)."
        echo "Continuando sin adjunte. El volumen EBS queda disponible para adjunte manual."
        SANDBOX_INSTANCE_ID=""
    fi
fi

if [ -n "$SANDBOX_INSTANCE_ID" ]; then
    echo "2.3 Adjuntar volumen a instancia sandbox $SANDBOX_INSTANCE_ID (/dev/sdf)"
    aws ec2 attach-volume \
        --volume-id "$VOLUME_ID" \
        --instance-id "$SANDBOX_INSTANCE_ID" \
        --device /dev/sdf
    aws ec2 wait volume-in-use --volume-ids "$VOLUME_ID"
    echo "Volumen adjunto. Instancia: $SANDBOX_INSTANCE_ID"
    echo "Conectate por SSH y ejecuta:"
    echo "  lsblk"
    echo "  sudo mkfs.ext4 /dev/xvdf"
    echo "  sudo mkdir -p /mnt/ape7-ebs"
    echo "  sudo mount /dev/xvdf /mnt/ape7-ebs"
    echo "  echo '/dev/xvdf  /mnt/ape7-ebs  ext4  defaults,nofail  0  2' | sudo tee -a /etc/fstab"
    echo "  df -h /mnt/ape7-ebs"
else
    echo "Volumen EBS $VOLUME_ID creado pero no adjunto (sin instancia destino)."
fi

echo "============================================================"
echo "ACTIVIDAD 3 - Snapshot y restauración de volumen EBS"
echo "============================================================"

echo "3.1 Crear snapshot del volumen EBS"
SNAP_ID=$(aws ec2 create-snapshot \
    --volume-id "$VOLUME_ID" \
    --description "$SNAPSHOT_DESC" \
    --tag-specifications "ResourceType=snapshot,Tags=[{Key=Name,Value=ape7-snapshot},{Key=APE,Value=7}]" \
    --query 'SnapshotId' --output text)
echo "Snapshot creado: $SNAP_ID"

echo "3.2 Esperar a que el snapshot se complete"
aws ec2 wait snapshot-completed --snapshot-ids "$SNAP_ID"

echo "3.3 Crear volumen nuevo a partir del snapshot (restauración)"
NEW_VOL_ID=$(aws ec2 create-volume \
    --snapshot-id "$SNAP_ID" \
    --availability-zone "$AZ" \
    --volume-type gp3 \
    --query 'VolumeId' --output text)
echo "Volumen restaurado desde snapshot: $NEW_VOL_ID"

echo "3.4 (Opcional) Adjuntar el volumen restaurado a la instancia del sandbox"
echo "aws ec2 attach-volume --volume-id $NEW_VOL_ID --instance-id $SANDBOX_INSTANCE_ID --device /dev/sdg"

echo ""
echo "============================================================"
echo "ACTIVIDAD 4 - Amazon EFS (archivos) - solo documentar/consultar"
echo "============================================================"
echo "EFS no se ejecuta automaticamente para evitar cargos continuos."
echo "Procedimiento desde consola AWS:"
echo "  1. Crear sistema de archivos EFS"
echo "  2. Grupo de seguridad puerto 2049 (NFS)"
echo "  3. Punto de montaje en al menos una AZ"
echo "  4. En instancia EC2 del sandbox:"
echo "     sudo mkdir -p /mnt/ape7-efs"
echo "     sudo mount -t efs -o tls <file-system-id>: / /mnt/ape7-efs"
echo "     df -h /mnt/ape7-efs"

echo ""
echo "============================================================"
echo "LIMPIEZA OPCIONAL (evitar cargos continuos en el sandbox)"
echo "============================================================"
echo "# aws ec2 detach-volume --volume-id \$VOLUME_ID --instance-id \$SANDBOX_INSTANCE_ID"
echo "# aws ec2 terminate-instances --instance-ids \$SANDBOX_INSTANCE_ID"
echo "# aws ec2 delete-volume --volume-id \$VOLUME_ID"
echo "# aws ec2 delete-volume --volume-id \$NEW_VOL_ID"
echo "# aws ec2 delete-snapshot --snapshot-id \$SNAP_ID"
echo "# aws s3 rb \"s3://\$BUCKET_NAME\" --force"

echo ""
echo "=== Fin script APE 7 (sandbox desde cero) ==="
echo "Bucket S3: $BUCKET_NAME"
echo "Volumen EBS: $VOLUME_ID"
echo "Snapshot: $SNAP_ID"
echo "Volumen restaurado: $NEW_VOL_ID"
