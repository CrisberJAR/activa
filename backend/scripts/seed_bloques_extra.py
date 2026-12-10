"""Agrega 4 bloques de ejemplo (7 encuestas cada uno) y una campaña en borrador por bloque.
También elimina el bloque de prueba «MATRIMONIO» si está vacío. Datos FICTICIOS.

Uso (desde backend/, con el entorno activado; antes: python -m scripts.respaldo):
    python -m scripts.seed_bloques_extra
Se puede ejecutar de nuevo: no duplica bloques ni campañas que ya existen.
"""
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import delete, func, select

from app.db import SessionLocal
from app.models import AnalisisBloque, Bloque, Campana, Encuesta, Usuario
from app.schemas import CampanaEntrada
from app.services import campanas as servicio
from app.services.auditoria import registrar

BLOQUES = [
    {
        "nombre": "Bloque 4 – Cafetaleros de Tingo María (ejemplo)",
        "descripcion": "Productores de café y cacao de Tingo María y Rupa Rupa. Datos ficticios.",
        "fecha_inicio": date(2026, 10, 26), "fecha_fin": date(2026, 11, 6), "activo": False,
    },
    {
        "nombre": "Bloque 5 – Mercado de Paucarbamba (ejemplo)",
        "descripcion": "Comerciantes del mercado de Paucarbamba (Amarilis) antes de fin de año. Datos ficticios.",
        "fecha_inicio": date(2026, 11, 9), "fecha_fin": date(2026, 11, 20), "activo": False,
    },
    {
        "nombre": "Bloque 6 – Papa y heladas de Panao y Ambo (ejemplo)",
        "descripcion": "Productores de papa de las partes altas de Panao y Ambo. Datos ficticios.",
        "fecha_inicio": date(2026, 11, 23), "fecha_fin": None, "activo": True,
    },
    {
        "nombre": "Bloque 7 – Mototaxistas de Pillco Marca (ejemplo)",
        "descripcion": "Mototaxistas y colectiveros de Pillco Marca y Cayhuayna. Datos ficticios.",
        "fecha_inicio": date(2026, 11, 30), "fecha_fin": None, "activo": True,
    },
]

# (bloque, nombre, zona, sector, ingreso, años, trabajadores, frecuencia, crédito, garantía,
#  necesidad, monto, plazo, temporada, riesgo, interés, contacto)
ENCUESTAS = [
    (0, "Aurelio Ventura Chuquiyauri", "Tingo María", "agricola", 2300, 14, 3, "cosecha", False, "propiedad",
     "Renovar plantas de café afectadas por la roya", 8000, 12, "lluvias", "lluvias", True, "visita"),
    (0, "Felícita Rengifo Panduro", "Tingo María", "agricola", 1900, 9, 2, "cosecha", True, "propiedad",
     "Comprar abono orgánico para el cacao antes de las lluvias", 4000, 9, "lluvias", "lluvias", True, "whatsapp"),
    (0, "Héctor Tananta Vásquez", "Rupa Rupa", "agricola", 2600, 20, 4, "cosecha", False, "aval",
     "Construir un secador solar para el café", 6000, 12, "lluvias", "lluvias", True, "llamada"),
    (0, "Rosaura Pinedo Saavedra", "Tingo María", "agricola", 1700, 7, 1, "cosecha", False, "ninguna",
     "Contratar jornaleros para la cosecha de cacao", 3000, 6, "transicion", "alza_precios", True, "whatsapp"),
    (0, "Leoncio Isuiza Ruiz", "Rupa Rupa", "agricola", 2000, 16, 2, "cosecha", True, "propiedad",
     "Reparar el camino de acceso a la chacra dañado por huaicos", 5000, 10, "lluvias", "lluvias", True, "visita"),
    (0, "Delia Arévalo Sangama", "Tingo María", "agricola", 1500, 5, 1, "cosecha", False, "ninguna",
     "Comprar una despulpadora de café", 3500, 8, "lluvias", "lluvias", False, "llamada"),
    (0, "Gerardo Macedo Tuanama", "Tingo María", "agricola", 2800, 22, 5, "cosecha", False, "propiedad",
     "Instalar drenajes para que no se encharque el cafetal", 7000, 12, "lluvias", "lluvias", True, "whatsapp"),

    (1, "Maribel Céspedes Laurencio", "Amarilis", "comerciante", 3200, 11, 2, "diaria", True, "aval",
     "Surtir juguetes y adornos para la campaña navideña", 6000, 4, "verano", "bajas_ventas", True, "whatsapp"),
    (1, "Óscar Mendoza Huerta", "Amarilis", "comerciante", 2700, 8, 1, "diaria", False, "propiedad",
     "Comprar panetones y chocolates al por mayor para diciembre", 4500, 3, "verano", "alza_precios", True, "llamada"),
    (1, "Juana Falcón Ventura", "Amarilis", "comerciante", 2100, 5, 0, "diaria", False, "ninguna",
     "Ampliar la variedad de ropa para Navidad y Año Nuevo", 3500, 5, "verano", "bajas_ventas", True, "whatsapp"),
    (1, "Ricardo Pajuelo Soria", "Amarilis", "comerciante", 3800, 15, 3, "diaria", True, "vehiculo",
     "Comprar útiles escolares para la campaña de marzo", 7000, 6, "verano", "bajas_ventas", True, "visita"),
    (1, "Lidia Ortega Malpartida", "Amarilis", "ambulante", 1300, 4, 0, "diaria", False, "ninguna",
     "Vender gelatinas y refrescos en las fiestas de fin de año", 1000, 3, "verano", "sequia", True, "whatsapp"),
    (1, "Fernando Huerta Cabrera", "Huánuco (Cercado)", "comerciante", 2400, 6, 1, "diaria", False, "aval",
     "Instalar una vitrina refrigerada para lácteos", 3000, 8, "verano", "sequia", False, "llamada"),
    (1, "Carmen Tolentino Rivera", "Amarilis", "comerciante", 2900, 9, 1, "diaria", False, "propiedad",
     "Pintar y mejorar el puesto para atraer clientes en diciembre", 2000, 4, "verano", "bajas_ventas", True, "whatsapp"),

    (2, "Benigno Huaranga Espíritu", "Panao", "agricola", 1400, 25, 2, "cosecha", False, "propiedad",
     "Comprar mallas y plásticos para proteger la papa de las heladas", 3000, 8, "invierno", "heladas", True, "visita"),
    (2, "Teresa Atencia Cajas", "Panao", "agricola", 1200, 18, 1, "cosecha", False, "ninguna",
     "Semilla de papa nativa resistente al frío", 2500, 6, "invierno", "heladas", True, "llamada"),
    (2, "Máximo Trujillo Sánchez", "Ambo", "agricola", 1800, 20, 3, "cosecha", True, "propiedad",
     "Construir un almacén para guardar la cosecha de papa", 6000, 12, "invierno", "heladas", True, "visita"),
    (2, "Eusebia Ramírez Lucas", "Ambo", "agricola", 1300, 12, 1, "cosecha", False, "aval",
     "Comprar fertilizante para la siembra grande", 3500, 8, "lluvias", "alza_precios", True, "whatsapp"),
    (2, "Cirilo Domínguez Pérez", "Panao", "agricola", 1100, 30, 2, "cosecha", False, "propiedad",
     "Instalar riego por aspersión contra las heladas", 5000, 12, "invierno", "heladas", True, "visita"),
    (2, "Agripina Valdivia Rosas", "Ambo", "agricola", 1500, 10, 1, "cosecha", False, "ninguna",
     "Comprar ovejas para no depender solo de la papa", 4000, 10, "todo_el_anio", "heladas", False, "llamada"),
    (2, "Julián Espinoza Correa", "Panao", "agricola", 1600, 15, 2, "cosecha", True, "aval",
     "Alquilar un tractor para preparar el terreno", 2000, 4, "lluvias", "lluvias", True, "whatsapp"),

    (3, "Kevin Sotelo Ramos", "Pillco Marca", "taxista", 1900, 3, 0, "diaria", True, "vehiculo",
     "Cambiar llantas del mototaxi antes de las lluvias", 1200, 4, "lluvias", "lluvias", True, "whatsapp"),
    (3, "Jhonatan Ponce Barrueta", "Pillco Marca", "taxista", 2100, 5, 0, "diaria", False, "vehiculo",
     "Comprar toldo y cortinas impermeables para el mototaxi", 800, 3, "lluvias", "lluvias", True, "whatsapp"),
    (3, "Elmer Figueroa Albino", "Pillco Marca", "taxista", 2500, 8, 0, "diaria", False, "vehiculo",
     "Hacer el mantenimiento completo del motor", 2000, 6, "lluvias", "lluvias", True, "llamada"),
    (3, "Yesenia Cabello Dávila", "Pillco Marca", "taxista", 1800, 2, 0, "diaria", False, "ninguna",
     "Dar la cuota inicial de un mototaxi propio", 5000, 18, "todo_el_anio", "alza_precios", True, "whatsapp"),
    (3, "Percy Aguirre Lázaro", "Amarilis", "taxista", 2300, 6, 0, "diaria", True, "vehiculo",
     "Pagar el SOAT y la revisión técnica", 900, 4, "todo_el_anio", "salud", True, "llamada"),
    (3, "Rolando Picón Tarazona", "Pillco Marca", "taxista", 2600, 10, 1, "diaria", False, "vehiculo",
     "Convertir el auto colectivo a GLP por el alza del combustible", 4500, 12, "todo_el_anio", "alza_precios", True, "whatsapp"),
    (3, "Noemí Villar Céspedes", "Pillco Marca", "taxista", 1700, 4, 0, "diaria", False, "aval",
     "Reparar la carrocería del mototaxi", 1500, 6, "lluvias", "lluvias", False, "llamada"),
]

# Una campaña por bloque: (bloque, tipo, temporada, público, necesidad, zona, plazo, meta, monto máximo)
CAMPANAS = [
    (0, "agro_clima", "lluvias", "Productores de café y cacao de Tingo María",
     "Proteger y renovar los cultivos de café y cacao ante las lluvias", "Tingo María, Rupa Rupa", 12, 15, 8000),
    (1, "campana_navidena", "verano", "Comerciantes del mercado de Paucarbamba",
     "Surtir mercadería para Navidad y Año Nuevo", "Amarilis", 4, 25, 6000),
    (2, "agro_clima", "invierno", "Productores de papa de Panao y Ambo",
     "Proteger la papa de las heladas y guardar la cosecha", "Panao, Ambo", 8, 15, 6000),
    (3, "movilidad", "lluvias", "Mototaxistas y colectiveros de Pillco Marca",
     "Poner a punto el vehículo para la temporada de lluvias", "Pillco Marca", 6, 20, 5000),
]


def eliminar_matrimonio(db, gerente):
    bloque = db.scalar(select(Bloque).where(Bloque.nombre == "MATRIMONIO"))
    if not bloque:
        print("El bloque MATRIMONIO ya no existe")
        return
    encuestas = db.scalar(select(func.count()).select_from(Encuesta).where(Encuesta.bloque_id == bloque.id))
    campanas = db.scalar(select(func.count()).select_from(Campana).where(Campana.bloque_id == bloque.id))
    if encuestas or campanas:
        print(f"MATRIMONIO tiene {encuestas} encuestas y {campanas} campañas: no se elimina")
        return
    db.execute(delete(AnalisisBloque).where(AnalisisBloque.bloque_id == bloque.id))
    db.delete(bloque)
    registrar(db, "bloque_eliminado", gerente, f"bloque {bloque.id} «MATRIMONIO» (vacío)")
    print("Eliminado: MATRIMONIO")


def main():
    with SessionLocal() as db:
        asesor = db.scalar(select(Usuario).where(Usuario.email == "asesor@activa.pe"))
        gerente = db.scalar(select(Usuario).where(Usuario.email == "gerente@activa.pe"))
        if not asesor or not gerente:
            print("Primero ejecuta: python -m scripts.seed_usuarios")
            return
        eliminar_matrimonio(db, gerente)

        bloques = []
        for datos in BLOQUES:
            bloque = db.scalar(select(Bloque).where(Bloque.nombre == datos["nombre"]))
            if bloque:
                print(f"Ya existe: {bloque.nombre} (no se agregan encuestas)")
                bloques.append((bloque, False))
                continue
            bloque = Bloque(**datos, creado_por=gerente.id)
            db.add(bloque)
            db.flush()
            bloques.append((bloque, True))
            print(f"Creado: {bloque.nombre}")

        creadas = 0
        for i, f in enumerate(ENCUESTAS):
            bloque, nuevo = bloques[f[0]]
            if not nuevo:
                continue
            db.add(Encuesta(
                bloque_id=bloque.id, asesor_id=asesor.id, nombre=f[1],
                telefono=f"90010{i:04d}",  # teléfonos ficticios
                zona=f[2], sector=f[3], ingreso_mensual=Decimal(f[4]), anios_negocio=f[5], trabajadores=f[6],
                frecuencia_ingresos=f[7], credito_vigente=f[8], garantia=f[9], necesidad=f[10],
                monto=Decimal(f[11]), plazo_meses=f[12], temporada_necesidad=f[13], riesgo_principal=f[14],
                interes_campana=f[15], contacto_preferido=f[16], consentimiento=True,
            ))
            creadas += 1
        db.commit()
        print(f"Encuestas de ejemplo creadas: {creadas}")

        inicio = date.today() + timedelta(days=3)
        for b, tipo, temporada, publico, necesidad, zona, plazo, meta, monto in CAMPANAS:
            bloque = bloques[b][0]
            if db.scalar(select(Campana).where(Campana.bloque_id == bloque.id)):
                print(f"Ya hay campaña para: {bloque.nombre}")
                continue
            entrada = CampanaEntrada(
                bloque_id=bloque.id, tipo_campana=tipo, temporada=temporada, publico_objetivo=publico,
                necesidad=necesidad, monto_maximo=Decimal(monto), plazo_meses=plazo, zona=zona,
                tipo_cliente="ambos", periodo_gracia_meses=0, fecha_inicio=inicio, duracion_semanas=8,
                presupuesto_difusion=Decimal(500), meta_creditos=meta, region="huanuco",
            )
            contenido, generado_con, error = servicio.generar_contenido(entrada, servicio.contexto_bloque(db, bloque.id))
            campana = Campana(nombre=contenido["nombre"], contenido=contenido, generado_con=generado_con,
                              creado_por=asesor.id)
            servicio.aplicar_entrada(campana, entrada)
            db.add(campana)
            db.flush()
            registrar(db, "campana_generada", asesor, f"campaña {campana.id} · {generado_con} (datos de ejemplo)")
            db.commit()
            print(f"Campaña en borrador: {campana.nombre} ({generado_con}{' · ' + error if error else ''})")


if __name__ == "__main__":
    main()
