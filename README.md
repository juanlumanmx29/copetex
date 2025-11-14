# Scrapers de Precios - Copete

Herramientas para extraer precios de licores desde supermercados chilenos.

## Archivos

### Scripts principales
- **[lider_scraper.py](lider_scraper.py)** - Scraper completo de Lider.cl con evasión de antibot
- **[jumbo.py](jumbo.py)** - Scraper de Jumbo.cl

### Datos
- **[datos_lider.csv](datos_lider.csv)** - 40 productos de piscos con precios unitarios
- **[piscos_jumbo.csv](piscos_jumbo.csv)** - Productos de Jumbo

### Documentación
- **[INSTRUCCIONES_ANTIBOT.md](INSTRUCCIONES_ANTIBOT.md)** - Guía sobre sistemas antibot

---

## Uso rápido

### Lider.cl (con antibot bypass)

```bash
python lider_scraper.py
```

**Características:**
- ✅ Evade sistemas antibot (PerimeterX)
- ✅ Detecta automáticamente packs (2x, 6x, 12x)
- ✅ Calcula precio unitario
- ✅ Paginación automática
- ✅ Exporta a CSV

**Resultado:** `datos_lider.csv` con 5 columnas:
- nombre
- precio_total
- cantidad_pack
- precio_unitario
- precio_unitario_numerico

---

## Requisitos

```bash
pip install undetected-chromedriver selenium selenium-stealth
```

---

## Ejemplo de salida

```csv
nombre,precio_total,cantidad_pack,precio_unitario,precio_unitario_numerico
Pack 6x Pisco Añejado En Roble 35° 1000cc,$59.990,6,$9.998,9998
Pisco Bou Legado Roble 40º 750 ml,$20.990,1,$20.990,20990
6x Pisco Alto Del Carmen 35° 750cc,$49.990,6,$8.332,8332
```

---

## Notas técnicas

### Antibot de Lider.cl
Lider.cl usa **PerimeterX**, un sistema antibot avanzado que detecta:
- WebDriver properties
- Fingerprinting del navegador
- Patrones de comportamiento

**Solución:** `undetected-chromedriver` parcha ChromeDriver para evitar detección.

### Lógica de packs
Detecta automáticamente cantidades en nombres:
- "6x Pisco" → divide precio por 6
- "Pack 12x Cerveza" → divide precio por 12
- Sin prefijo → cantidad = 1

---

## Troubleshooting

**Error: "Robot or human?"**
- El antibot está activo
- El script esperará automáticamente
- Si es necesario, resuelve el CAPTCHA manualmente

**Sin precios extraídos:**
- Verifica `debug_productos.html`
- Aumenta tiempos de espera en `esperar_humano()`

---

Desarrollado para IronDevz/Copete
