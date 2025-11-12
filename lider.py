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

URL_BASE = "https://www.lider.cl/catalogo/search?Ntt=pisco"

chrome_options = Options()
chrome_options.add_argument("--headless")  # comentar si quieres ver el navegador
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--window-size=1920,1080")
chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36")

# ================================================================
# CONFIGURAR DRIVER
# ================================================================

try:
    print("🔍 Instalando/actualizando ChromeDriver...")
    driver_path = ChromeDriverManager().install()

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

    # Lider usa diferentes selectores, aquí hay varios intentos comunes
    selectores_productos = [
        "div.product-card",
        "div[class*='product']",
        "article[class*='product']",
        "div.grid-pod",
        "div[data-test='product-item']"
    ]

    productos = []
    for selector in selectores_productos:
        try:
            productos = driver.find_elements(By.CSS_SELECTOR, selector)
            if len(productos) > 0:
                print(f"✅ Encontrados {len(productos)} productos con selector: {selector}")
                break
        except:
            continue

    if len(productos) == 0:
        print("⚠️ No se encontraron productos. Imprimiendo HTML para debug...")
        print(driver.page_source[:500])
        return []

    data = []

    for p in productos:
        try:
            # Intentar varios selectores para el nombre
            nombre = None
            selectores_nombre = [
                "h2", "h3", "h4",
                "div[class*='name']",
                "span[class*='title']",
                "a[class*='product-name']",
                "div.title"
            ]

            for sel in selectores_nombre:
                try:
                    nombre = p.find_element(By.CSS_SELECTOR, sel).text.strip()
                    if nombre:
                        break
                except:
                    continue

            if not nombre:
                nombre = "Sin nombre"

            # Intentar varios selectores para el precio
            precio = None
            selectores_precio = [
                "span[class*='price']",
                "div[class*='price']",
                "span[class*='Price']",
                "div.price",
                "span.price-value",
                "p[class*='price']"
            ]

            for sel in selectores_precio:
                try:
                    precio_elem = p.find_element(By.CSS_SELECTOR, sel)
                    precio_text = precio_elem.text.strip()
                    if precio_text and "$" in precio_text:
                        precio = precio_text
                        break
                except:
                    continue

            if not precio:
                precio = "No disponible"

            # Solo agregar si tiene al menos nombre válido
            if nombre != "Sin nombre":
                data.append({"nombre": nombre, "precio": precio})

        except Exception as e:
            print(f"⚠️ Error al procesar un producto: {e}")
            continue

    return data

def scroll_pagina():
    """Hace scroll para cargar productos lazy-loaded"""
    last_height = driver.execute_script("return document.body.scrollHeight")

    for i in range(3):  # 3 scrolls
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

# ================================================================
# SCRAPING PRINCIPAL
# ================================================================

driver.get(URL_BASE)
print(f"📍 Navegando a: {URL_BASE}")
time.sleep(5)

# Hacer scroll para cargar productos
scroll_pagina()

productos_totales = []
pagina = 1

while True:
    print(f"🔎 Scrapeando página {pagina}...")
    productos = extraer_productos()
    productos_totales.extend(productos)

    print(f"   📦 Productos encontrados en esta página: {len(productos)}")

    # Buscar botón de paginación
    try:
        # Intentar varios selectores para el botón "Siguiente"
        botones_siguiente = [
            "button[aria-label*='siguiente']",
            "button[aria-label*='next']",
            "a[class*='next']",
            "button.next",
            "a.pagination-next",
            "button[class*='pagination-next']"
        ]

        boton_siguiente = None
        for selector in botones_siguiente:
            try:
                boton_siguiente = driver.find_element(By.CSS_SELECTOR, selector)
                if boton_siguiente.is_displayed() and boton_siguiente.is_enabled():
                    print(f"   ➡️ Botón siguiente encontrado: {selector}")
                    break
                else:
                    boton_siguiente = None
            except:
                continue

        if boton_siguiente:
            driver.execute_script("arguments[0].click();", boton_siguiente)
            pagina += 1
            time.sleep(4)
            scroll_pagina()
        else:
            print("✅ No hay más páginas o no se encontró botón siguiente.")
            break

    except Exception as e:
        print(f"✅ Fin de paginación: {e}")
        break

    # Límite de seguridad
    if pagina > 20:
        print("⚠️ Límite de 20 páginas alcanzado")
        break

# ================================================================
# GUARDAR RESULTADOS
# ================================================================

output_file = "piscos_lider.csv"
with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
    fieldnames = ["nombre", "precio"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(productos_totales)

print(f"\n✅ Se guardaron {len(productos_totales)} productos en '{output_file}'")

driver.quit()
