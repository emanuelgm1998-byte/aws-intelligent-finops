![AWS Intelligent FinOps](assets/banner.svg)

# AWS Intelligent FinOps & Terraform Optimizer

**Analyze. Optimize. Automate. Save.**

Architecture V2 · Serie 06/07 · Desarrollo 0.1.0 · [English](README.md)

Repositorio local para analizar Terraform, evaluar costos con supuestos explícitos y generar propuestas HCL revisables. El código original permanece intacto y los costos desconocidos no se convierten en cero.

## Ejecutar

~~~powershell
.\scripts\install.ps1
.\.venv\Scripts\python.exe -m finops_platform dashboard
~~~

Abre http://127.0.0.1:8790. La demo utiliza precios y datos sintéticos. La interfaz pertenece al proyecto y no es la consola oficial de AWS.

![Dashboard propio con datos sintéticos](assets/dashboard.png)

Incluye análisis estático, escenarios financieros, propuestas con diff y hashes, reportes, perfiles, pruebas y siete raíces Terraform de componentes de infraestructura.

La especificación comercial completa permanece en implementación. No se ha desplegado AWS ni publicado este repositorio en GitHub.

[Estado detallado](IMPLEMENTATION-STATUS.md) · [Validación](VALIDATION.md) · [Metodología](FINANCIAL-METHODOLOGY.md)
