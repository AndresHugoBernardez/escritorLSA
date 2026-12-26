# ============================================================
# CONVERTIR PNG A SVG VECTORIAL CON POTRACE 1.16
# Entrada: fondo negro + líneas blancas
# Salida: trazados negros + fondo transparente
# Tamaño de visualización: 800 x 800 px
# Sin suavizado, optimización ni eliminación de motas
# ============================================================

$carpeta = "C:\Users\Andrux\Downloads\senias"
$potrace = Join-Path $carpeta "potrace.exe"
$salida  = Join-Path $carpeta "SVG_Potrace_800"

# Verificar que Potrace exista
if (!(Test-Path $potrace)) {
    Write-Host "ERROR: No se encuentra potrace.exe en $carpeta" -ForegroundColor Red
    exit
}

# Crear carpeta de salida
New-Item -ItemType Directory -Path $salida -Force | Out-Null

# Limpiar registro anterior de errores
$archivoErrores = Join-Path $salida "errores.txt"
Remove-Item $archivoErrores -ErrorAction SilentlyContinue

Add-Type -AssemblyName System.Drawing

$imagenes = Get-ChildItem -Path $carpeta -Filter "*.png" -File

if ($imagenes.Count -eq 0) {
    Write-Host "No se encontraron archivos PNG." -ForegroundColor Yellow
    exit
}

$total = $imagenes.Count
$actual = 0

foreach ($imagen in $imagenes) {

    $actual++
    $nombre = $imagen.BaseName
    $pbm = Join-Path $salida "$nombre.pbm"
    $svg = Join-Path $salida "$nombre.svg"

    $bitmap = $null

    try {
        Write-Host "[$actual/$total] Procesando $($imagen.Name)..."

        # Cargar PNG original
        $bitmap = [System.Drawing.Bitmap]::new($imagen.FullName)

        $ancho = $bitmap.Width
        $alto  = $bitmap.Height

        # Crear PBM ASCII (P1)
        # En PBM: 1 = negro, 0 = blanco.
        # Las líneas blancas originales se convierten en negro.
        # El fondo negro original se convierte en blanco.

        $lineas = New-Object 'System.Collections.Generic.List[string]'
        $lineas.Add("P1")
        $lineas.Add("$ancho $alto")

        for ($y = 0; $y -lt $alto; $y++) {

            $fila = New-Object System.Text.StringBuilder

            for ($x = 0; $x -lt $ancho; $x++) {

                $p = $bitmap.GetPixel($x, $y)

                # Componer transparencia sobre fondo negro
                $factor = $p.A / 255.0

                $r = [int]($p.R * $factor)
                $g = [int]($p.G * $factor)
                $b = [int]($p.B * $factor)

                # Nivel de gris
                $gris = [int](0.299 * $r + 0.587 * $g + 0.114 * $b)

				if ($gris -gt 220) {
					[void]$fila.Append("1 ")
				}
				else {
					[void]$fila.Append("0 ")
				}
            }

            $lineas.Add($fila.ToString().TrimEnd())
        }

        # Guardar PBM temporal
        [System.IO.File]::WriteAllLines(
            $pbm,
            $lineas,
            [System.Text.Encoding]::ASCII
        )

        # Liberar memoria
        $bitmap.Dispose()
        $bitmap = $null

        # Vectorizar con Potrace
        # Sin optimización adicional de curvas
        # Sin eliminación de motas
        & $potrace $pbm -s -i -O 0 -t 0 -o $svg

        if ($LASTEXITCODE -ne 0 -or !(Test-Path $svg)) {
            throw "Potrace no pudo generar el SVG (código $LASTEXITCODE)."
        }

        # Ajustar tamaño de visualización
        [xml]$documento = Get-Content -LiteralPath $svg -Raw
        $raiz = $documento.DocumentElement

        $raiz.SetAttribute("width", "800px")
        $raiz.SetAttribute("height", "800px")

        $documento.Save($svg)

        # Eliminar PBM temporal
        Remove-Item $pbm -Force -ErrorAction SilentlyContinue

        Write-Host "  OK: $nombre.svg" -ForegroundColor Green
    }
    catch {
        $mensaje = "$($imagen.Name): $($_.Exception.Message)"
        Add-Content -LiteralPath $archivoErrores -Value $mensaje
        Write-Host "  ERROR: $mensaje" -ForegroundColor Red
    }
    finally {
        if ($null -ne $bitmap) {
            $bitmap.Dispose()
        }
    }
}

Write-Host ""
Write-Host "Proceso terminado." -ForegroundColor Cyan
Write-Host "SVG generados en: $salida"
Write-Host "Archivos PNG originales conservados: Sí"

if (Test-Path $archivoErrores) {
    Write-Host "Hay errores. Consulta: $archivoErrores" -ForegroundColor Yellow
}
