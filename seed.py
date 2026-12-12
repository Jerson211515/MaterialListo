"""
seed.py
-------
Carga DATOS DE PRUEBA en MaterialListo:
  - 1 administrador y 1 docente de prueba
  - 5 sesiones de aprendizaje con sus materiales de ayuda (PDF generados aquí)

Uso:
    python seed.py

ATENCIÓN: borra la base de datos actual y la vuelve a crear desde cero.
"""

import os
import shutil

import generador_materiales as gen
from app import create_app, db
from app.models import Material, Sesion, Usuario
from pypdf import PdfReader

AUTOR = gen.AUTOR
LICENCIA = gen.LICENCIA

# ------------------------------------------------------------------
# Contenido de las sesiones (todo de autoría propia)
# ------------------------------------------------------------------
SESIONES = [
    {
        "titulo": "Sumamos con objetos de la chacra",
        "area": "Matemática",
        "grado": "2.º grado",
        "multigrado": True,
        "proposito": "Resolver problemas de juntar cantidades usando objetos de su entorno "
                     "(semillas, frutos, piedritas) y representarlos con sumas de hasta 20.",
        "momentos": [
            ("Inicio (15 min)", ["Conversamos sobre lo que cosechan las familias.",
                                 "Planteamos: Ana juntó 6 naranjas y Luis 5, ¿cuántas juntaron?"]),
            ("Desarrollo (60 min)", ["Manipulan semillas para juntar cantidades.",
                                     "Representan con dibujos y luego con números.",
                                     "Trabajan las fichas del cuadernillo en parejas."]),
            ("Cierre (15 min)", ["Comparten cómo resolvieron.",
                                 "Reflexionamos: ¿dónde usamos la suma en casa?"]),
        ],
        "materiales": [
            ("contar", "Contamos naranjas", "imagen",
             "Lámina para contar, colorear y escribir la cantidad.", {"grupos": [3, 5, 7, 4, 6]}),
            ("completar", "Completo las sumas", "completar",
             "Diez sumas con apoyo de recuadros para la respuesta.",
             {"indicacion": "Resuelve cada suma y escribe el resultado en el recuadro.",
              "items": ["6 + 5 =", "8 + 3 =", "4 + 9 =", "7 + 7 =", "10 + 6 =",
                        "5 + 8 =", "9 + 2 =", "12 + 4 =", "3 + 6 =", "11 + 7 ="],
              "recuadro": True}),
            ("tarjetas", "Dominó de sumas", "juego",
             "Tarjetas para recortar y jugar en grupos de 3 o 4.",
             {"indicacion": "Recorta las tarjetas y une cada suma con su resultado.",
              "textos": ["3 + 4", "7", "5 + 5", "10", "6 + 2", "8", "9 + 3", "12",
                         "4 + 4", "8 ", "2 + 9", "11", "7 + 6", "13", "8 + 7", "15"],
              "columnas": 4}),
            ("sopa", "Sopa de números", "sopa_letras",
             "Encuentra los números escritos en letras.",
             {"palabras": ["UNO", "DOS", "TRES", "CUATRO", "CINCO", "SEIS", "SIETE", "OCHO"],
              "semilla": 11}),
        ],
    },
    {
        "titulo": "Leemos y escribimos sobre los animales de la comunidad",
        "area": "Comunicación",
        "grado": "3.º grado",
        "multigrado": True,
        "proposito": "Leer textos breves sobre animales de la comunidad y escribir oraciones "
                     "completas usando mayúscula inicial y punto final.",
        "momentos": [
            ("Inicio (15 min)", ["Dialogamos: ¿qué animales crían en casa?",
                                 "Escribimos en la pizarra los nombres que dicen."]),
            ("Desarrollo (60 min)", ["Leemos un texto breve sobre la gallina y el cuy.",
                                     "Completan oraciones y juegan a la memoria de palabras.",
                                     "Cada estudiante escribe dos oraciones sobre su animal favorito."]),
            ("Cierre (15 min)", ["Leen sus oraciones en voz alta.",
                                 "Revisamos juntos la mayúscula y el punto."]),
        ],
        "materiales": [
            ("sopa", "Sopa de letras de animales", "sopa_letras",
             "Ocho animales de la comunidad escondidos.",
             {"palabras": ["GALLINA", "VACA", "CERDO", "PATO", "PERRO", "GATO", "CUY", "LORO"],
              "semilla": 21}),
            ("completar", "Completo las oraciones", "completar",
             "Oraciones con una palabra faltante.",
             {"indicacion": "Escribe la palabra que falta en cada oración.",
              "items": ["La gallina pone ____________ en su nido.",
                        "El ____________ come hierba en el campo.",
                        "Mi perro cuida la ____________ por las noches.",
                        "El pato nada en el ____________.",
                        "El gato toma ____________ en su plato.",
                        "El loro repite las ____________ que escucha."]}),
            ("colorear", "Pintamos el río y sus peces", "colorear",
             "Lámina de contornos gruesos para colorear.",
             {"indicacion": "Colorea los peces y escribe una oración sobre ellos.",
              "escena": [("pez", 4.5, 15, 1.3), ("pez", 11.5, 18, 1.1), ("pez", 9, 10, 1.4),
                         ("sol", 16, 22.5, 1.0), ("arbol", 5, 3, 0.9)]}),
            ("tarjetas", "Memoria de palabras", "juego",
             "Pares de tarjetas para jugar a la memoria.",
             {"indicacion": "Recorta, voltea las tarjetas y encuentra los pares iguales.",
              "textos": ["GALLINA", "GALLINA", "VACA", "VACA", "CUY", "CUY",
                         "PATO", "PATO", "LORO", "LORO", "GATO", "GATO"],
              "columnas": 3}),
        ],
    },
    {
        "titulo": "Conocemos las partes de la planta",
        "area": "Ciencia y Tecnología",
        "grado": "4.º grado",
        "multigrado": True,
        "proposito": "Identificar las partes de la planta y explicar la función de cada una "
                     "a partir de la observación de plantas de la escuela y la chacra.",
        "momentos": [
            ("Inicio (15 min)", ["Salimos a observar una planta del patio.",
                                 "Preguntamos: ¿por dónde toma agua la planta?"]),
            ("Desarrollo (60 min)", ["Dibujan la planta observada y nombran sus partes.",
                                     "Unen cada parte con su función.",
                                     "Resuelven la sopa de letras en parejas."]),
            ("Cierre (15 min)", ["Explican con sus palabras la función de la raíz.",
                                 "Compromiso: cuidar las plantas de la escuela."]),
        ],
        "materiales": [
            ("unir", "Cada parte con su función", "completar",
             "Une la parte de la planta con lo que hace.",
             {"pares": [("Raíz", "Absorbe agua del suelo"), ("Tallo", "Sostiene a la planta"),
                        ("Hoja", "Produce alimento con la luz"), ("Flor", "Forma la semilla"),
                        ("Fruto", "Protege las semillas")]}),
            ("sopa", "Sopa de letras de la planta", "sopa_letras",
             "Partes de la planta escondidas.",
             {"palabras": ["RAIZ", "TALLO", "HOJA", "FLOR", "FRUTO", "SEMILLA", "SUELO", "AGUA"],
              "semilla": 31}),
            ("colorear", "Coloreo el jardín", "colorear",
             "Flores y árboles para colorear y señalar sus partes.",
             {"indicacion": "Colorea y escribe RAÍZ, TALLO, HOJA y FLOR donde corresponda.",
              "escena": [("flor", 5, 6, 1.6), ("flor", 10, 6, 1.4), ("arbol", 15.5, 4, 1.1),
                         ("sol", 5, 21, 1.0)]}),
        ],
    },
    {
        "titulo": "Cuidamos el agua de nuestra comunidad",
        "area": "Personal Social",
        "grado": "5.º grado",
        "multigrado": False,
        "proposito": "Proponer acciones para cuidar el agua de la comunidad, reconociendo "
                     "de dónde proviene y cómo se contamina.",
        "momentos": [
            ("Inicio (15 min)", ["Preguntamos: ¿de dónde viene el agua que tomamos?",
                                 "Escuchamos experiencias de las familias."]),
            ("Desarrollo (60 min)", ["Analizamos situaciones de uso y desperdicio del agua.",
                                     "Juegan con tarjetas de preguntas en equipos.",
                                     "Elaboran un compromiso del aula."]),
            ("Cierre (15 min)", ["Presentan su compromiso.",
                                 "Lo colocan en un lugar visible de la escuela."]),
        ],
        "materiales": [
            ("tarjetas", "Tarjetas de preguntas sobre el agua", "juego",
             "Preguntas para jugar en equipos.",
             {"indicacion": "Recorta las tarjetas. Cada equipo saca una y responde.",
              "textos": ["¿De dónde viene\nel agua que\ntomamos?", "Nombra dos formas\nde ahorrar agua",
                         "¿Qué pasa si\nbotamos basura\nal río?", "¿Por qué debemos\nhervir el agua?",
                         "¿Cómo podemos\njuntar agua\nde lluvia?", "Di una acción para\ncuidar la quebrada"],
              "columnas": 2, "alto": 4.2}),
            ("sopa", "Sopa de letras del agua", "sopa_letras",
             "Palabras sobre el cuidado del agua.",
             {"palabras": ["AGUA", "RIO", "LLUVIA", "CUIDAR", "LIMPIA", "HERVIR", "AHORRO", "VIDA"],
              "semilla": 41}),
            ("colorear", "Una gota con mensaje", "colorear",
             "Gota grande para colorear y escribir un mensaje.",
             {"indicacion": "Colorea la gota y escribe dentro un mensaje para cuidar el agua.",
              "escena": [("gota", 10.5, 8, 3.2), ("sol", 4, 21, 0.8)]}),
        ],
    },
    {
        "titulo": "Contamos y ordenamos números hasta 20",
        "area": "Matemática",
        "grado": "1.º grado",
        "multigrado": True,
        "proposito": "Contar colecciones de hasta 20 objetos y ordenar números "
                     "de menor a mayor usando material concreto.",
        "momentos": [
            ("Inicio (15 min)", ["Cantamos contando del 1 al 20.",
                                 "Contamos los estudiantes del aula."]),
            ("Desarrollo (60 min)", ["Cuentan semillas y forman grupos.",
                                     "Completan secuencias numéricas.",
                                     "Juegan bingo de números."]),
            ("Cierre (15 min)", ["¿Qué número va después del 15?",
                                 "Ordenan tarjetas de números en la pizarra."]),
        ],
        "materiales": [
            ("completar", "Completo las secuencias", "completar",
             "Escribe los números que faltan.",
             {"indicacion": "Escribe los números que faltan en cada serie.",
              "items": ["1   2   ___   4   ___   6", "5   6   7   ___   ___   10",
                        "10   11   ___   13   ___   15", "14   ___   16   17   ___   19",
                        "___   3   4   ___   6   7", "15   16   ___   ___   19   20"]}),
            ("tarjetas", "Bingo de números", "juego",
             "Cartillas y números para jugar bingo.",
             {"indicacion": "Recorta los números. La profesora o el profesor los canta.",
              "textos": [str(n) for n in range(1, 21)], "columnas": 4, "alto": 2.6}),
            ("contar", "Cuento y escribo", "imagen",
             "Grupos de naranjas para contar.",
             {"grupos": [2, 4, 6, 8, 9]}),
            ("colorear", "Coloreo mi comunidad", "colorear",
             "Casas, árboles y sol para colorear y contar.",
             {"indicacion": "Colorea. Luego cuenta cuántas casas y árboles hay.",
              "escena": [("casa", 3, 5, 1.0), ("casa", 11, 5, 0.9), ("arbol", 8.5, 4, 0.8),
                         ("arbol", 17, 4, 0.8), ("sol", 15, 21, 1.1)]}),
        ],
    },
]


def _generar(tipo_generador, ruta, titulo, datos):
    """Llama al generador correcto según el tipo de material."""
    if tipo_generador == "sopa":
        gen.sopa_letras(ruta, titulo, datos["palabras"], semilla=datos["semilla"])
    elif tipo_generador == "completar":
        gen.completar(ruta, titulo, datos["indicacion"], datos["items"], datos.get("recuadro", False))
    elif tipo_generador == "unir":
        gen.unir(ruta, titulo, datos["pares"])
    elif tipo_generador == "tarjetas":
        alto = datos.get("alto", 3.2) * gen.cm
        gen.tarjetas(ruta, titulo, datos["indicacion"], datos["textos"], datos["columnas"], alto)
    elif tipo_generador == "colorear":
        gen.colorear(ruta, titulo, datos["indicacion"], datos["escena"])
    elif tipo_generador == "contar":
        gen.contar(ruta, titulo, datos["grupos"])


def _info_pdf(ruta):
    return len(PdfReader(ruta).pages), max(1, round(os.path.getsize(ruta) / 1024))


def cargar():
    app = create_app()
    with app.app_context():
        carpeta = app.config["UPLOAD_FOLDER"]

        # Reinicia base de datos y archivos
        db.drop_all()
        db.create_all()
        shutil.rmtree(carpeta, ignore_errors=True)
        os.makedirs(carpeta, exist_ok=True)

        admin = Usuario(nombre="Administrador MaterialListo", correo="admin@materiallisto.pe", rol="admin")
        admin.set_password("Admin2026!")
        docente = Usuario(nombre="Rosa Docente (prueba)", correo="docente@materiallisto.pe",
                          rol="docente", institucion="I.E. rural multigrado (demo)")
        docente.set_password("Docente2026!")
        db.session.add_all([admin, docente])
        db.session.commit()

        for i, datos in enumerate(SESIONES, start=1):
            nombre_sesion = f"demo_sesion_{i}.pdf"
            ruta_sesion = os.path.join(carpeta, nombre_sesion)
            gen.sesion(ruta_sesion, datos)
            paginas, peso = _info_pdf(ruta_sesion)

            sesion = Sesion(
                titulo=datos["titulo"], area=datos["area"], grado=datos["grado"],
                apto_multigrado=datos["multigrado"], proposito=datos["proposito"],
                archivo_pdf=nombre_sesion, paginas=paginas, peso_kb=peso,
                autor=AUTOR, licencia=LICENCIA, creado_por_id=admin.id,
            )
            db.session.add(sesion)
            db.session.flush()

            for j, (generador, titulo, tipo, descripcion, extra) in enumerate(datos["materiales"], start=1):
                nombre = f"demo_s{i}_m{j}.pdf"
                ruta = os.path.join(carpeta, nombre)
                _generar(generador, ruta, titulo, extra)
                paginas, peso = _info_pdf(ruta)
                db.session.add(Material(
                    sesion_id=sesion.id, titulo=titulo, tipo=tipo, descripcion=descripcion,
                    archivo_pdf=nombre, paginas=paginas, peso_kb=peso, blanco_negro=True,
                    autor=AUTOR, licencia=LICENCIA,
                ))
        db.session.commit()

        print("Datos de prueba cargados:")
        print(f"  {Sesion.query.count()} sesiones y {Material.query.count()} materiales")
        print("  Admin:   admin@materiallisto.pe   / Admin2026!")
        print("  Docente: docente@materiallisto.pe / Docente2026!")


if __name__ == "__main__":
    cargar()
