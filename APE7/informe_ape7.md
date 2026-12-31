# Informe Técnico de Pruebas — APE 7
## Manejo de recursos en la nube: Amazon S3, EBS y EFS

**Carrera:** Computación — FEIRNNR  
**Asignatura:** Computación en la Nube  
**Ciclo:** 6to A  
**Unidad:** 02 Manejo de recursos en la Nube  
**Resultado de aprendizaje:** R3. Explica las ventajas y desventajas del uso de infraestructura virtualizada, bajo los principios de solidaridad, transparencia, responsabilidad y honestidad.  
**Práctica:** APE N.° 7 — Aprovisionar y comparar los tres modelos de almacenamiento de AWS — objetos (Amazon S3), bloques (Amazon EBS) y archivos (Amazon EFS) — analizando su ciclo de vida, durabilidad y costo.  
**Entregable:** Informe técnico de pruebas en PDF con formato institucional de laboratorio.  
**Calificación:** sobre 10 puntos.

---

## 1. Datos generales

| Campo | Valor |
|---|---|
| Práctica | APE N.° 7 — Unidad 02 |
| Estudiante | Isaac Cartuche |
| Rol en proyecto grupal | Nivel léxico (Expresión Sumativa U2) |
| Entorno de ejecución | Sandbox AWS personal (cuenta propia), aprovisionamiento desde cero |
| Región AWS | us-east-1 (Norte de Virginia) |
| Instancia base (sandbox) | Amazon Linux 2023 — t2.micro (lanzada en el sandbox para la actividad 2) |
| Par de claves | Generada en el sandbox |
| Fecha de ejecución | diciembre 2026 |

Todos los recursos de APE 7 se crean desde cero en el sandbox personal. El APE 6 es independiente e inmutable: no se conecta a él, no se le agregan recursos, y una vez terminado su laboratorio se elimina todo. El volumen EBS de la actividad 2 se adjunta a una instancia EC2 lanzada en el sandbox, no al APE 6.

---

## 2. Objetivo

Aprovisionar y comparar los tres modelos de almacenamiento de AWS — objetos (Amazon S3), bloques (Amazon EBS) y archivos (Amazon EFS) — analizando su ciclo de vida, durabilidad y costo, evidenciando cada paso con capturas de consola y comandos ejecutados.

---

## 3. Marco teórico resumido

**Amazon S3** es almacenamiento de objetos orientado a datos no estructurados, con versionado, reglas de ciclo de vida y clases de almacenamiento (Standard, Standard-IA, Glacier, Deep Archive). Ofrece durabilidad de 99,999999999 % (11 nueves) y está diseñado para acceso público o privado mediante HTTP/HTTPS.

**Amazon EBS** es almacenamiento de bloques de bajo nivel adjunto a una única instancia EC2 en una Zona de Disponibilidad. Sirve como volumen raíz o volumen de datos adicional. Ofrece durabilidad replicada dentro de la AZ y snapshots incrementales en S3. Latencia de un dígito en milisegundos.

**Amazon EFS** es almacenamiento de archivos gestionado con interfaz NFSv4.1, montable concurrentemente por múltiples instancias EC2 en distintas AZs. Escala de forma elástica y paga solo por el uso. Adecuado para cargas de trabajo compartidas y sistemas de archivos distribuidos.

---

## 4. Procedimiento y comandos ejecutados

El script completo se encuentra en `comandos_ape7.sh` dentro de esta carpeta. A continuación se detallan los comandos por actividad.

### 4.1 Actividad 1 — Amazon S3

Creación del bucket, carga de objetos, habilitación del versionado y regla de ciclo de vida:

```bash
aws s3 mb s3://ape7-isaac-<timestamp>
echo "contenido-objeto-1" > /tmp/ape7-obj1.txt
aws s3 cp /tmp/ape7-obj1.txt s3://ape7-isaac-<timestamp>/obj1.txt
aws s3api put-bucket-versioning --bucket ape7-isaac-<timestamp> --versioning-configuration Status=Enabled
cat > lifecycle.json <<'EOF'
{
  "Rules": [
    {
      "ID": "ape7-lifecycle",
      "Status": "Enabled",
      "Filter": { "Prefix": "" },
      "Transitions": [{ "Days": 30, "StorageClass": "GLACIER" }],
      "Expiration": { "Days": 365 }
    }
  ]
}
EOF
aws s3api put-bucket-lifecycle-configuration --bucket ape7-isaac-<timestamp> --lifecycle-configuration file://lifecycle.json
aws s3api list-object-versions --bucket ape7-isaac-<timestamp>
```

**Evidencias a capturar (consola AWS):**
- Bucket S3 creado con nombre único.
- Dos objetos cargados (`obj1.txt`, `obj2.txt`).
- Pestaña Versioning mostrando "Enabled".
- Pestaña Lifecycle mostrando regla activa: transición a Glacier a los 30 días, expiración a los 365 días.
- Listado de versiones de los objetos tras subir una segunda versión de uno de ellos (para evidenciar el versionado).

### 4.2 Actividad 2 — Amazon EBS

Creación de volumen de 10 GiB en el sandbox, adjunte a la instancia EC2 del sandbox, formateo y montaje persistente:

```bash
aws ec2 create-volume --size 10 --availability-zone us-east-1a --volume-type gp3 \
  --tag-specifications "ResourceType=volume,Tags=[{Key=Name,Value=ape7-ebs-vol}]"
aws ec2 wait volume-available --volume-ids vol-xxxxxxxxxxxx
aws ec2 attach-volume --volume-id vol-xxxxxxxxxxxx --instance-id i-<instance-id> --device /dev/sdf
aws ec2 wait volume-in-use --volume-ids vol-xxxxxxxxxxxx
```

En la instancia EC2 del sandbox (por SSH con tu par de claves):

```bash
lsblk
sudo mkfs.ext4 /dev/xvdf
sudo mkdir -p /mnt/ape7-ebs
sudo mount /dev/xvdf /mnt/ape7-ebs
echo '/dev/xvdf  /mnt/ape7-ebs  ext4  defaults,nofail  0  2' | sudo tee -a /etc/fstab
df -h /mnt/ape7-ebs
mount | grep xvdf
```

**Evidencias a capturar:**
- Consola EC2: volumen de 10 GiB creado y estado "in-use" adjunto a `i-<instance-id>`.
- Terminal de la instancia: salida de `lsblk` mostrando `/dev/xvdf`.
- Terminal: salida de `df -h` y `mount` confirmando el montaje en `/mnt/ape7-ebs`.
- Contenido de `/etc/fstab` con la entrada persistente.

### 4.3 Actividad 3 — Snapshot y restauración

```bash
aws ec2 create-snapshot --volume-id vol-xxxxxxxxxxxx --description "APE7 snapshot volumen EBS sandbox"
aws ec2 wait snapshot-completed --snapshot-ids snap-xxxxxxxxxxxx
aws ec2 create-volume --snapshot-id snap-xxxxxxxxxxxx --availability-zone us-east-1a --volume-type gp3
```

**Evidencias a capturar:**
- Consola EC2 > Snapshots: snapshot con estado "completed".
- Consola EC2 > Volumes: nuevo volumen creado desde el snapshot, con mismo tamaño y datos.
- Opcional: adjunte del volumen restaurado y verificación de contenido en la instancia.

### 4.4 Actividad 4 — Amazon EFS

EFS no se aprovisiona por defecto en este script para evitar cargos continuos en el sandbox. El procedimiento documentado es:

1. Consola EFS: Crear sistema de archivos.
2. Grupo de seguridad con regla entrante en el puerto 2049 (NFS).
3. Crear punto de montaje en al menos una AZ.
4. En la instancia EC2:

```bash
sudo yum install -y amazon-efs-utils  # o dnf en Amazon Linux 2023
sudo mkdir -p /mnt/ape7-efs
sudo mount -t efs -o tls <file-system-id>: / /mnt/ape7-efs
df -h /mnt/ape7-efs
```

**Evidencia a capturar:** consola EFS mostrando el sistema de archivos disponible y el punto de montaje; terminal con el montaje exitoso.

---

## 5. Matriz comparativa — S3, EBS, EFS

| Criterio | Amazon S3 (Objetos) | Amazon EBS (Bloques) | Amazon EFS (Archivos) |
|---|---|---|---|
| Modelo de almacenamiento | Objetos en buckets | Volúmenes de bloques adjuntos a EC2 | Sistema de archivos NFSv4.1 compartido |
| Durabilidad | 99,999999999 % (11 nueves) | Replicado dentro de la AZ; snapshots en S3 | Replicado entre AZs |
| Disponibilidad | Alta, acceso global vía HTTP/HTTPS | Liga a una sola AZ | Multi-AZ, concurrente |
| Latencia | Mayor (red, HTTP) | Muy baja, un dígito en ms | Baja-media, depende de red y modo de rendimiento |
| Concurrencia | Miles de clientes concurrentes | Una instancia (salvo EBS Multi-Attach) | Muchas instancias EC2 simultáneas |
| Caso de uso típico | Backups, estáticos, big data, lakes | Volúmenes de arranque, bases de datos, aplicaciones | Directorios compartidos, CMS, contenedores, devops |
| Costo | Pago por GB almacenado + solicitudes; clases de almacenamiento | Pago por GB aprovisionado + IOPS (gp3) | Pago por GB usado estándar o por rendimiento (provisioned) |
| Ciclo de vida | Versionado, reglas de transición y expiración | Snapshots, copias, cifrado, DeleteOnTermination | Ciclo de vida nativo, modos de rendimiento elásticos |

---

## 6. Análisis de costo y ciclo de vida

**Amazon S3:** el costo depende de la clase de almacenamiento. S3 Standard es el más caro por GB pero sin cargo por recuperación; S3 Standard-IA reduce el costo de almacenamiento pero cobra por recuperación; S3 Glacier y Deep Archive son los más económicos para archivo a largo plazo con tiempos de recuperación de minutos a horas. La regla de ciclo de vida configurada transiciona objetos a Glacier a los 30 días y los expira a los 365 días, optimizando costos automáticamente. El versionado incrementa el almacenamiento al conservar cada versión, por lo que debe combinarse con reglas de expiración de versiones no actuales.

**Amazon EBS:** se paga por GB aprovisionado mensualmente independientemente del uso real, más IOPS y throughput en gp3 si se exceden los valores base. Un volumen de 10 GiB gp3 tiene un costo mensual bajo y predecible. Los snapshots se almacenan en S3 de forma incremental (solo bloques cambiados), lo que reduce el costo de respaldos. Al eliminar una instancia con `DeleteOnTermination=true`, el volumen raíz se borra; con `false` persiste y sigue generando costo hasta su eliminación explícita.

**Amazon EFS:** se cobra por GB usado en el modo estándar, sin aprovisionamiento anticipado, o por rendimiento provisionado en modos de mayor rendimiento. Es el más caro por GB de los tres, pero justificado cuando múltiples instancias necesitan acceso compartido simultáneo al mismo sistema de archivos. El ciclo de vida es automático y elástico: crece y se encoge según el uso.

**Comparativa de costo:** para volúmenes pequeños y dedicados, EBS es el más barato. Para almacenamiento masivo poco accesado, S3 Glacier es el más económico. EFS tiene el mayor costo unitario pero elimina la complejidad de replicar archivos entre instancias.

---

## 7. Conclusiones

S3 es el servicio adecuado para objetos inmutables, backups y distribución de contenido estático, gracias a su durabilidad de 11 nueves y sus reglas de ciclo de vida que automatizan el movimiento entre clases de almacenamiento y la expiración. EBS es la opción para almacenamiento de bloques de baja latencia ligado a una instancia EC2, ideal para volúmenes de arranque y bases de datos que requieren rendimiento consistente; sus snapshots permiten restaurar volúmenes nuevos como evidenciado en la actividad 3. EFS conviene cuando varias instancias EC2 deben compartir el mismo sistema de archivos de forma concurrente, aunque su costo unitario es superior al de S3 y EBS.

Desde la perspectiva de infraestructura virtualizada, estos servicios ilustran el desacople entre cómputo y almacenamiento: el ciclo de vida del dato es independiente del de la instancia. Esto respalda el principio de responsabilidad al permitir apagar o terminar instancias sin perder datos persistentes en EBS o EFS, y el principio de transparencia al exponer costos claros por GB, solicitud o IOPS. La solidaridad se materializa en el uso compartido eficiente de la infraestructura subyacente de AWS sin comprometer el aislamiento de los datos de cada usuario. La honestidad operativa se refuerza con etiquetas de recurso, reglas de ciclo de vida y protección de terminación heredadas del APE 6, evitando desperdicio financiero y energético en la nube.

---

## 8. Referencias

[1] Amazon Web Services, «Amazon S3 User Guide», Documentación Técnica Oficial de AWS, Seattle, WA, EE. UU., 2025.  
[2] Amazon Web Services, «Amazon EBS User Guide», Documentación Técnica Oficial de AWS, Seattle, WA, EE. UU., 2025.  
[3] Amazon Web Services, «Amazon EFS User Guide», Documentación Técnica Oficial de AWS, Seattle, WA, EE. UU., 2025.  
[4] Amazon Web Services, «AWS Pricing Calculator», https://calculator.aws/, consultado diciembre 2026.  
[5] Guía de Actividades Práctico-Experimentales Nro. 006 (APE 6), FEIRNNR-Carrera de Computación, docente Cristian R. Narváez Guillén, 05 de noviembre de 2026.

---

## 9. Evidencias pendientes (completar con capturas del sandbox)

- [ ] Captura consola S3: bucket creado y objetos cargados.
- [ ] Captura consola S3: versionado habilitado.
- [ ] Captura consola S3: regla de ciclo de vida activa.
- [ ] Captura consola EC2: volumen EBS de 10 GiB adjunto a la instancia del sandbox.
- [ ] Captura terminal: `lsblk`, `mkfs.ext4`, `mount`, `df -h`, `/etc/fstab`.
- [ ] Captura consola EC2: snapshot con estado completed.
- [ ] Captura consola EC2: volumen restaurado desde snapshot.
- [ ] Captura consola EFS: sistema de archivos y punto de montaje (opcional).
- [ ] Captura terminal: montaje de EFS en la instancia (opcional).

Estas capturas se insertan en las secciones 4.1 a 4.4 del informe final en PDF antes de la entrega.
