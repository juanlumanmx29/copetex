"""
Scraper FINAL de Lider.cl con todas las mejoras:
- undetected-chromedriver para evitar antibot
- Extracción correcta de precios
- Lógica de packs (2x, 6x, 12x, etc) para calcular precio unitario
- Paginación completa
- Manejo de errores robusto
"""
import csv
import time
import random
import re
import ssl
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Fix SSL certificate verification
ssl._create_default_https_context = ssl._create_unverified_context

URL_BASE = "https://www.lider.cl/browse/bebidas-y-licores/destilados/pisco/45297969_02390463_55366838"

def esperar_humano(min_sec=2, max_sec=5):
    """Espera aleatoria para simular comportamiento humano"""
    time.sleep(random.uniform(min_sec, max_sec))

def scroll_suave(driver, scrolls=3):
    """Hace scroll suave como un humano"""
    last_height = driver.execute_script("return document.body.scrollHeight")

    for i in range(scrolls):
        scroll_amount = random.randint(300, 700)
        for step in range(5):
            driver.execute_script(f"window.scrollBy(0, {scroll_amount // 5});")
            time.sleep(random.uniform(0.1, 0.3))

        esperar_humano(0.5, 1.5)

        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

def extraer_cantidad_pack(nombre):
    """
    Extrae la cantidad del pack del nombre del producto.
    Ejemplos: "6x Pisco" -> 6, "2x Vino" -> 2, "Pack 12x Cerveza" -> 12
    """
    # Buscar patrones como "6x", "2x", "12x" al inicio o después de "Pack"
    patron = r'(?:^|Pack\s+)(\d+)x'
    match = re.search(patron, nombre, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return 1

def limpiar_precio(precio_texto):
    """
    Limpia el texto del precio y lo convierte a número.
    Ejemplo: "$38.990" -> 38990
    """
    if not precio_texto or precio_texto == "No disponible":
        return None

    # Remover símbolos y espacios
    precio_limpio = re.sub(r'[^\d]', '', precio_texto)

    try:
        return int(precio_limpio)
    except:
        return None

def extraer_productos(driver):
    """Extrae productos de la página actual con toda la información"""
    esperar_humano(3, 5)

    # Múltiples selectores para productos (el sitio puede usar diferentes estructuras)
    selectores_productos = [
        "div[data-testid='list-view']",
        "article[data-testid='product-item']",
        "div[data-automation-id='product-item']",
        "[class*='product-grid'] > div",
    ]

    productos = []
    for selector in selectores_productos:
        productos = driver.find_elements(By.CSS_SELECTOR, selector)
        if len(productos) > 0:
            print(f"   ✓ Usando selector: {selector}")
            break

    if len(productos) == 0:
        print("⚠️ No se encontraron productos con ningún selector")
        return []

    print(f"✅ Encontrados {len(productos)} elementos de productos")
    data = []

    for idx, p in enumerate(productos, 1):
        try:
            # Scroll al producto para asegurar que cargue
            try:
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", p)
                time.sleep(0.3)
            except:
                pass

            # Extraer nombre con múltiples intentos
            nombre = "Sin nombre"
            selectores_nombre = [
                "span[data-automation-id='product-title']",
                "[data-testid='product-title']",
                "h2[class*='product-title']",
                "a[class*='product-title']",
            ]

            for sel in selectores_nombre:
                try:
                    elem = p.find_element(By.CSS_SELECTOR, sel)
                    nombre = elem.text.strip()
                    if nombre:
                        break
                except:
                    continue

            # Extraer precio con múltiples intentos
            precio_texto = None
            selectores_precio = [
                "div[data-automation-id='product-price']",
                "[data-testid='product-price']",
                "span[class*='price']",
                "[class*='ProductPrice']",
            ]

            for sel in selectores_precio:
                try:
                    precio_container = p.find_element(By.CSS_SELECTOR, sel)
                    # Intentar varios sub-selectores dentro del contenedor
                    sub_selectores = [
                        "div.mr1.mr2-xl.b.black",
                        "span[class*='price']",
                        "[class*='Price-sc']",
                        "div[class*='black']",
                    ]

                    for sub_sel in sub_selectores:
                        try:
                            precio_elem = precio_container.find_element(By.CSS_SELECTOR, sub_sel)
                            precio_texto = precio_elem.text.strip()
                            if precio_texto and '$' in precio_texto:
                                break
                        except:
                            continue

                    if precio_texto and '$' in precio_texto:
                        break
                except:
                    continue

            # Si no encontró precio, buscar en todo el elemento
            if not precio_texto or '$' not in precio_texto:
                try:
                    texto_completo = p.text
                    match = re.search(r'\$[\d,.]+', texto_completo)
                    if match:
                        precio_texto = match.group(0)
                except:
                    pass

            # Procesar datos
            if nombre != "Sin nombre":
                cantidad_pack = extraer_cantidad_pack(nombre)
                precio_total = limpiar_precio(precio_texto)

                if precio_total:
                    precio_unitario = round(precio_total / cantidad_pack)
                    data.append({
                        "nombre": nombre,
                        "precio_total": f"${precio_total:,}".replace(',', '.'),
                        "cantidad_pack": cantidad_pack,
                        "precio_unitario": f"${precio_unitario:,}".replace(',', '.'),
                        "precio_unitario_numerico": precio_unitario
                    })
                    print(f"   [{idx}] {nombre[:50]}... | Total: ${precio_total:,} | Pack: {cantidad_pack}x | Unitario: ${precio_unitario:,}")
                else:
                    # Agregar sin precio
                    data.append({
                        "nombre": nombre,
                        "precio_total": "No disponible",
                        "cantidad_pack": cantidad_pack,
                        "precio_unitario": "No disponible",
                        "precio_unitario_numerico": None
                    })
                    print(f"   [{idx}] {nombre[:50]}... | Precio no disponible")

        except Exception as e:
            print(f"⚠️ Error al procesar producto {idx}: {e}")
            continue

    return data

def main():
    print("=" * 80)
    print("🚀 SCRAPER DE LIDER.CL - VERSIÓN FINAL")
    print("=" * 80)

    # Configurar opciones
    options = uc.ChromeOptions()
    options.add_argument("--window-size=1920,1080")

    # Crear driver
    driver = uc.Chrome(options=options, use_subprocess=True)

    try:
        # Navegar a página principal primero
        print("\n🏠 Paso 1: Navegando a página principal...")
        driver.get("https://www.lider.cl")
        esperar_humano(5, 8)

        # Simular comportamiento humano
        print("👤 Paso 2: Simulando comportamiento humano...")
        scroll_suave(driver, 2)
        esperar_humano(3, 6)

        # Navegar a categoría
        print("📍 Paso 3: Navegando a categoría de piscos...")
        driver.get(URL_BASE)
        esperar_humano(10, 15)

        # Verificar antibot
        page_content = driver.page_source.lower()
        if "robot" in page_content or "captcha" in page_content:
            print("⚠️ DETECTADO: Página antibot")
            print("💡 Esperando resolución automática...")
            esperar_humano(15, 20)
            driver.refresh()
            esperar_humano(10, 15)

            page_content = driver.page_source.lower()
            if "robot" in page_content:
                print("⚠️ Antibot aún presente, esperando 60 segundos adicionales...")
                print("   (Puedes resolver el CAPTCHA manualmente si aparece)")
                esperar_humano(60, 60)

        # Scroll inicial
        print("\n📜 Paso 4: Cargando productos con scroll...")
        scroll_suave(driver, 4)
        esperar_humano(2, 4)

        productos_totales = []
        pagina = 1

        print("\n" + "=" * 80)
        print("🔎 INICIANDO EXTRACCIÓN DE PRODUCTOS")
        print("=" * 80)

        while True:
            print(f"\n📄 PÁGINA {pagina}")
            print("-" * 80)

            productos = extraer_productos(driver)

            if len(productos) == 0:
                print("⚠️ No se encontraron productos en esta página")
                if pagina == 1:
                    print("❌ Error crítico: No se pudo extraer ningún producto")
                    # Guardar HTML para debug
                    with open("debug_productos.html", "w", encoding="utf-8") as f:
                        f.write(driver.page_source)
                    print("   HTML guardado en: debug_productos.html")
                break

            productos_totales.extend(productos)
            print(f"\n   📦 Productos en esta página: {len(productos)}")
            print(f"   📊 Total acumulado: {len(productos_totales)}")

            # Buscar botón de página siguiente
            print(f"\n   🔍 Buscando botón 'Siguiente'...")

            try:
                # Scroll hasta el final para ver la paginación
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                esperar_humano(2, 3)

                selectores_siguiente = [
                    "button[aria-label*='siguiente' i]",
                    "button[aria-label*='Siguiente']",
                    "a[aria-label*='siguiente' i]",
                    "button[data-testid*='pagination-next']",
                    "button:has-text('Siguiente')",
                    "[class*='pagination'] button[class*='next']",
                ]

                boton_encontrado = False
                for selector in selectores_siguiente:
                    try:
                        botones = driver.find_elements(By.CSS_SELECTOR, selector)
                        for boton in botones:
                            if boton.is_displayed() and boton.is_enabled():
                                texto_boton = boton.text or boton.get_attribute('aria-label') or ''
                                print(f"   ✓ Botón encontrado: '{texto_boton}' con selector: {selector}")

                                # Scroll al botón
                                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", boton)
                                esperar_humano(1, 2)

                                # Click
                                driver.execute_script("arguments[0].click();", boton)
                                print(f"   ➡️ Navegando a página {pagina + 1}...")

                                pagina += 1
                                esperar_humano(5, 8)
                                scroll_suave(driver, 3)
                                boton_encontrado = True
                                break
                    except Exception as e:
                        continue

                    if boton_encontrado:
                        break

                if not boton_encontrado:
                    print("   ✅ No hay más páginas (no se encontró botón 'Siguiente')")
                    break

            except Exception as e:
                print(f"   ✅ Fin de paginación: {e}")
                break

            # Límite de seguridad
            if pagina > 50:
                print("⚠️ Límite de 50 páginas alcanzado")
                break

        # Guardar resultados
        print("\n" + "=" * 80)
        print("💾 GUARDANDO RESULTADOS")
        print("=" * 80)

        if len(productos_totales) > 0:
            output_file = "datos_lider.csv"
            with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
                fieldnames = ["nombre", "precio_total", "cantidad_pack", "precio_unitario", "precio_unitario_numerico"]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(productos_totales)

            print(f"\n✅ ÉXITO: Guardados {len(productos_totales)} productos en '{output_file}'")
            print(f"\n📊 ESTADÍSTICAS:")
            print(f"   - Total productos: {len(productos_totales)}")

            con_precio = [p for p in productos_totales if p['precio_unitario_numerico'] is not None]
            sin_precio = len(productos_totales) - len(con_precio)

            print(f"   - Con precio: {len(con_precio)}")
            print(f"   - Sin precio: {sin_precio}")

            if len(con_precio) > 0:
                precios = [p['precio_unitario_numerico'] for p in con_precio]
                print(f"   - Precio unitario mínimo: ${min(precios):,}")
                print(f"   - Precio unitario máximo: ${max(precios):,}")
                print(f"   - Precio unitario promedio: ${sum(precios)//len(precios):,}")

        else:
            print("\n❌ ERROR: No se pudo extraer ningún producto")
            print("   Verifica el archivo 'debug_productos.html' para más detalles")

    except Exception as e:
        print(f"\n❌ ERROR CRÍTICO: {e}")
        import traceback
        traceback.print_exc()

    finally:
        print("\n⏸️  El navegador se mantendrá abierto 10 segundos...")
        time.sleep(10)
        driver.quit()
        print("✅ Navegador cerrado")
        print("\n" + "=" * 80)

if __name__ == "__main__":
    main()
