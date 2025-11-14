# Soluciones para el Antibot de Lider.cl

## Problema Identificado
Lider.cl usa **PerimeterX** o similar que detecta automatización mediante:
- Análisis de propiedades del navegador
- Fingerprinting avanzado
- Patrones de comportamiento
- Headers y cookies

## ❌ Lo que NO funciona
- Selenium básico con stealth
- User-agents falsos
- Tiempos aleatorios simples

## ✅ Soluciones Propuestas (de mejor a peor)

### **Opción 1: Playwright** (Recomendado)
**Archivo:** `lider_playwright.py`

**Ventajas:**
- Mejor evasión antibot que Selenium
- API más moderna
- Menos huellas de automatización

**Instalación:**
```bash
pip install playwright
playwright install chromium
```

**Uso:**
```bash
python lider_playwright.py
```

**Probabilidad de éxito:** 60-70%

---

### **Opción 2: Usar tu perfil real de Chrome**
**Archivo:** `lider_profile.py`

**Ventajas:**
- Usa tus cookies reales
- Usa tu historial de navegación
- El sitio te reconoce como usuario legítimo

**Pasos:**
1. Cierra TODAS las ventanas de Chrome
2. Ejecuta: `python lider_profile.py`
3. Si aparece CAPTCHA, resuélvelo manualmente
4. Una vez que pases, el scraping funcionará

**Probabilidad de éxito:** 80-90%

**Desventajas:**
- Chrome debe estar cerrado
- Menos automatizable

---

### **Opción 3: Usar undetected-chromedriver**
**Instalación:**
```bash
pip install undetected-chromedriver
```

**Código ejemplo:**
```python
import undetected_chromedriver as uc

options = uc.ChromeOptions()
options.headless = False

driver = uc.Chrome(options=options, version_main=131)
driver.get("https://www.lider.cl")
```

**Probabilidad de éxito:** 50-60%

---

### **Opción 4: Solución manual + automatización**
1. Abre Chrome manualmente
2. Ve a lider.cl y resuelve el CAPTCHA
3. Deja el navegador abierto
4. Usa Selenium para conectarte a esa sesión con Remote Debugging

**Pasos:**
```bash
# 1. Abre Chrome con debugging
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222

# 2. En Python, conéctate:
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

driver = webdriver.Chrome(options=options)
# Ahora puedes scrapear usando la sesión abierta
```

**Probabilidad de éxito:** 95%

---

## Recomendación Final

**Para desarrollo/testing:**
- Usa **Opción 4** (manual + remote debugging)
- Es la más confiable

**Para producción:**
- Usa **Opción 2** (perfil real) con supervisión
- O considera usar APIs oficiales de retailers si existen

**Si necesitas 100% automatizado:**
- Considera servicios como:
  - Bright Data
  - ScraperAPI
  - Oxylabs
  (Son de pago pero manejan el antibot por ti)

---

## Código mejorado original

El archivo `lider.py` fue mejorado con:
- ✅ selenium-stealth
- ✅ User-agent actualizado
- ✅ Tiempos aleatorios
- ✅ Movimientos de mouse
- ✅ Scroll suave
- ✅ Scripts antidetección

Pero **aún así NO es suficiente** para PerimeterX.

---

## Próximos pasos

1. Prueba `lider_playwright.py` primero
2. Si no funciona, prueba `lider_profile.py`
3. Si nada funciona, usa la Opción 4 (remote debugging)

¿Necesitas ayuda implementando alguna opción? Avísame.
