# Intelligent FinOps — ficha de evaluación

[English](COMMERCIAL-BRIEF.md) · [Alcance técnico](README.es.md) · [Metodología financiera](FINANCIAL-METHODOLOGY.md)

## La decisión que facilita

¿La evidencia disponible justifica económicamente un cambio de infraestructura? El motor local permite que ingeniería cloud y finanzas revisen los mismos supuestos, comparen escenarios e inspeccionen una modificación Terraform propuesta.

Esta versión de desarrollo incluye inspección local de Terraform, estimaciones por dimensiones declaradas, escenarios financieros con Decimal, propuestas HCL aisladas y dashboard de consulta. Los catálogos completos de precios, descubrimiento cloud e integraciones de aprobación productiva quedan fuera del flujo local entregado.

## Primer piloto acotado

Ejecutar la demostración sintética y luego seleccionar una entrada local compatible y un cambio propuesto. Explicitar línea base, supuestos de carga, fecha del precio, región y moneda. Exportar reporte financiero y diff HCL aislado para revisión conjunta de ingeniería y finanzas.

| Elemento de revisión | Entregable a inspeccionar | Pregunta de aceptación |
| --- | --- | --- |
| Cobertura de costos | Subtotal de dimensiones compatibles e incógnitas visibles | ¿Qué costos están incluidos, omitidos o sujetos a supuestos? |
| Economía del escenario | Línea base, costos recurrentes, implementación y ROI | ¿Concilian las dimensiones compatibles y se mantiene coherencia de demanda y moneda? |
| Propuesta de infraestructura | HCL exportado, comparación estructural, diff y hashes | ¿El cambio está dentro del alcance compatible y conserva intacta la fuente original? |
| Transferencia de la decisión | Reporte y supuestos registrados | ¿Puede otro revisor reproducir el escenario e identificar la evidencia pendiente? |

Los precios de la demostración son sintéticos. Ahorro y recuperación de inversión proyectados son resultados de escenarios, no resultados observados de facturación ni garantías.

## Información para evaluar un caso del comprador

Aportar Terraform saneado o Plan JSON suministrado, precios regionales fechados, supuestos de uso, costos de implementación y línea base del negocio. Los archivos y planes pueden contener información sensible; revisarlos antes de compartirlos. La evaluación local no requiere credenciales AWS.

El acuerdo debe definir tipos de recursos y dimensiones de costo compatibles, evidencia faltante y tipos de propuestas permitidos. El trabajo productivo requiere además aprobación autenticada, controles de cambios de fuente, aceptación del cambio y un período de medición posterior. La identidad del revisor local es simulada.

## Alcance comercial

Una evaluación puede entregar un registro de supuestos, reporte del escenario dentro del alcance compatible y una propuesta revisada para un cambio. Recolectores, catálogos, dashboards o automatización de despliegue adicionales requieren alcance explícito de implementación. Consultar la [matriz de cobertura](docs/RESOURCE-COVERAGE.md) antes de seleccionar una carga.

Licencia, implementación, costos operativos y soporte requieren acuerdo. La disponibilidad pública del código no concede derechos comerciales. Este repositorio no incluye servicio gestionado de optimización, compromiso de ahorro ni SLA.

## Comenzar por una decisión de costos

[Conversar con Emanuel Gonzalez Michea](https://www.linkedin.com/in/emanuel-gonzalez-michea/) indicando cambio de infraestructura, evidencia de costos disponible y responsable de la decisión. Mantener secretos y datos de infraestructura de clientes fuera de canales públicos.

[Comparar soluciones del portafolio](https://github.com/emanuelgm1998-byte/emanuelgm1998-byte/blob/main/SOLUTIONS.es.md)
