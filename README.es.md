![AWS Intelligent FinOps & Terraform Optimizer](assets/banner.png)

# AWS Intelligent FinOps & Terraform Optimizer

**Analyze. Optimize. Automate. Save.**

Architecture V2 · Serie 06/07 · Desarrollo 0.1.0 · Objetivo 1.0.0 · [English](README.md)

Plataforma local para convertir configuración Terraform y evidencia financiera en propuestas de optimización revisables. Permite inspeccionar infraestructura, estimar dimensiones de costo, comparar escenarios y generar cambios HCL sin conectarse a AWS.

El flujo local está implementado. La especificación comercial completa y la integración cloud permanecen en desarrollo. [Estado](IMPLEMENTATION-STATUS.md) · [Validación](VALIDATION.md)

## Uso empresarial

Ingenieros cloud y consultores pueden revisar los supuestos económicos de un cambio antes de introducir riesgo de despliegue. Los archivos originales permanecen intactos, los costos desconocidos son visibles y cada propuesta incluye evidencia, diff y hashes.

El producto funciona independientemente de los otros repositorios de la serie, de una cuenta AWS y de APIs de IA pagadas.

## Arquitectura

![Flujo local implementado con fondo blanco](architecture/diagrams/local-flow.png)

El motor inspecciona archivos suministrados, relaciona precios y consumo explícitos, calcula escenarios y genera propuestas aisladas. El dashboard obtiene sus resultados del backend Python. Los componentes Terraform cloud se mantienen separados del funcionamiento local.

[Infraestructura](terraform/README.md) · [Decisiones](ARCHITECTURE-DECISIONS.md) · [Metodología financiera](FINANCIAL-METHODOLOGY.md)

## Capacidades

- **Inspección Terraform.** Análisis estático HCL y Plan JSON proporcionado, con tratamiento de valores desconocidos y sensibles.
- **Estimación de costos.** Relación explícita entre región, precio, unidad y consumo; precios vencidos y cobertura incompleta permanecen visibles.
- **Escenarios financieros.** Cálculos con Decimal, conciliación, distribución, compromisos, anomalías, proyecciones y ROI.
- **Recomendaciones con evidencia.** La ausencia de métricas suficientes genera una indicación de investigación.
- **Propuestas HCL.** Cambios literales permitidos, comparación estructural, preservación del original y artefactos revisables.
- **Entrega local.** CLI, perfiles, dashboard React, reportes, instaladores y ZIP reproducible.

La matriz contempla 17 tipos de recursos Terraform correspondientes a 18 categorías de servicios. La demo usa precios sintéticos; no representa precios oficiales ni una factura completa. [Cobertura](docs/RESOURCE-COVERAGE.md)

## Dashboard propio — vista previa local

![Dashboard independiente con datos sintéticos](assets/dashboard.png)

Esta interfaz pertenece al proyecto. **No es la consola oficial de AWS**. El proyecto es independiente y no está afiliado ni respaldado por AWS.

Las siete vistas muestran resumen, análisis Terraform, oportunidades, proyecciones/anomalías, propuestas, ROI y reportes. La interfaz actual es una vista de solo lectura de la demo.

## Perfiles e integración

| Perfil | Disponible actualmente | Evolución prevista |
| --- | --- | --- |
| Starter | Motor local compartido y configuración de desarrollo | Revisión individual |
| Professional | Motor local compartido y configuración de desarrollo | Optimización en equipos |
| Enterprise | Motor local compartido y configuración de desarrollo | Asignación organizacional e integración cloud |

El selector de perfiles está implementado; los niveles comerciales diferenciados siguen pendientes. Todos conservan las mismas restricciones de seguridad.

## Inicio rápido

Requiere Python 3.10+, Node.js y npm. Ejecuta desde la raíz.

**PowerShell**

~~~powershell
.\scripts\install.ps1
.\.venv\Scripts\python.exe -m finops_platform dashboard
~~~

**Bash**

~~~bash
bash scripts/install.sh
.venv/bin/python -m finops_platform dashboard
~~~

Abre http://127.0.0.1:8790. Detén el servidor con Ctrl+C. La instalación fue probada en Windows; la ejecución nativa en Linux sigue pendiente.

## Mapa del repositorio

| Ruta | Contenido |
| --- | --- |
| [finops_platform](finops_platform/) | Motores, CLI, propuestas y servidor local |
| [dashboard/frontend](dashboard/frontend/) | Interfaz React y TypeScript |
| [terraform](terraform/) | Siete raíces de componentes y pruebas simuladas |
| [config](config/) / [profiles](profiles/) | Configuración y perfiles |
| [tests](tests/) / [examples](examples/) | Pruebas y entradas sintéticas |
| [scripts](scripts/) / [docs](docs/) | Instalación y documentación |

## Seguridad y verificación

Las identidades de revisión son simuladas. El filtrado de claves sensibles no garantiza detectar todos los secretos de un HCL arbitrario. Los archivos de entrada y las propuestas deben tratarse como confidenciales.

Pasaron 44 pruebas Python, Ruff, compilación TypeScript/Vite, navegación en escritorio/móvil y validación de las siete raíces Terraform con proveedores simulados. La instalación limpia y repetida funcionó; dos paquetes equivalentes produjeron el mismo SHA-256. [Evidencia](VALIDATION.md)

La integración cloud, los catálogos completos, los escáneres y otras capacidades avanzadas siguen pendientes. No se afirma certificación productiva.

## Distribución comercial

El ZIP incluye código, documentación y manifiesto SHA-256. Excluye credenciales, datos locales, estado Terraform y cachés. Esta entrega de desarrollo no equivale a la versión comercial objetivo 1.0.0.

[Descargar paquete](https://github.com/emanuelgm1998-byte/aws-intelligent-finops/releases/tag/v0.1.0-development) · [Alcance comercial](PRODUCT.md) · [Dependencias](docs/DEPENDENCIES.md)

Para licenciamiento o implementación, [contacta a Emanuel Gonzalez Michea](https://www.linkedin.com/in/emanuel-gonzalez-michea/).

## Autor y credenciales

**Emanuel Gonzalez Michea** · [GitHub](https://github.com/emanuelgm1998-byte) · [LinkedIn](https://www.linkedin.com/in/emanuel-gonzalez-michea/)

<a href="https://www.credly.com/badges/c7b45e88-75bf-41cf-9637-da95e00c4543"><img src="assets/aws-developer.png" width="126" height="126" alt="AWS Certified Developer – Associate"></a>
<a href="https://www.credly.com/badges/896d0fff-96f8-4eb8-8428-bc3d9430b7ce"><img src="assets/security-plus.png" width="126" height="126" alt="CompTIA Security+ ce"></a>
