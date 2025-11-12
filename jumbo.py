import csv
import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# ================================================================
# CONFIGURACIÓN
# ================================================================

URL_BASE = "https://www.jumbo.cl/licores-bebidas-y-aguas/destilados/pisco"

chrome_options = Options()
chrome_options.add_argument("--headless")  # comentar si quieres ver el navegador
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--window-size=1920,1080")

# ================================================================
# CONFIGURAR DRIVER
# ================================================================

try:
    print("🔍 Instalando/actualizando ChromeDriver...")
    driver_path = ChromeDriverManager().install()

    # Verificamos que el archivo descargado sea el binario real
    if not driver_path.endswith("chromedriver"):
        raise Exception(f"Ruta incorrecta del driver: {driver_path}")

    print(f"✅ Driver correcto en: {driver_path}")

    service = Service(executable_path=driver_path)
    driver = webdriver.Chrome(service=service, options=chrome_options)

except Exception as e:
    print(f"❌ Error al iniciar ChromeDriver: {e}")
    print("👉 Sugerencia: ejecuta 'rm -rf ~/.wdm' y vuelve a correr este script.")
    raise SystemExit(1)

# ================================================================
# FUNCIONES
# ================================================================

def extraer_productos():
    """Extrae los productos visibles en la página actual."""
    time.sleep(3)
    productos = driver.find_elements(By.CSS_SELECTOR, "div[data-cnstrc-item-name]")
    data = []

    for p in productos:
        try:
            nombre = p.get_attribute("data-cnstrc-item-name").strip()
        except:
            nombre = "Sin nombre"

        # Buscar el precio “Paga $…”, si existe
        try:
            precio_paga = p.find_element(By.XPATH, ".//span[contains(text(), 'Paga $')]").text.strip()
            precio = precio_paga.replace("Paga ", "")
        except:
            # Si no hay "Paga", usar el precio normal
            try:
                precio_normal = p.find_element(By.CSS_SELECTOR, "div.flex.items-baseline.text-neutral700.gap-2").text.strip()
                precio = precio_normal.split(" ")[0]
            except:
                precio = "No disponible"

        data.append({"nombre": nombre, "precio": precio})
    return data

# ================================================================
# SCRAPING PRINCIPAL
# ================================================================

driver.get(URL_BASE)
time.sleep(5)

productos_totales = []
pagina = 1

while True:
    print(f"🔎 Scrapeando página {pagina}...")
    productos = extraer_productos()
    productos_totales.extend(productos)

    # Buscar botón "Siguiente" (→)
    try:
        boton_siguiente = driver.find_element(By.CSS_SELECTOR, "button[aria-label='Next page']")
        if boton_siguiente.is_enabled():
            driver.execute_script("arguments[0].click();", boton_siguiente)
            pagina += 1
            time.sleep(4)
        else:
            break
    except:
        print("✅ No hay más páginas.")
        break

# ================================================================
# GUARDAR RESULTADOS
# ================================================================

output_file = "piscos_jumbo.csv"
with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
    fieldnames = ["nombre", "precio"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(productos_totales)

print(f"\n✅ Se guardaron {len(productos_totales)} productos en '{output_file}'")

driver.quit()
