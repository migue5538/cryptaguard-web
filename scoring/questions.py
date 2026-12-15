"""Cuestionario del Score, versionado. Sin dependencias de Django.

Para cambiar preguntas, pesos o factores: copia la versión vigente en una nueva clave de
QUESTIONNAIRES (p. ej. "2027.1"), haz los cambios allí y apunta CURRENT_VERSION a ella.
Los resultados guardados siguen mostrándose con la versión con la que se hicieron.
"""

from dataclasses import dataclass
from decimal import Decimal

GOOD = Decimal("0")
PARTIAL = Decimal("0.5")
BAD = Decimal("1")
UNKNOWN = Decimal("0.75")


@dataclass(frozen=True)
class Option:
    id: str
    text: str
    factor: Decimal


@dataclass(frozen=True)
class Area:
    id: str
    name: str
    impact: str


@dataclass(frozen=True)
class Question:
    id: str
    area: str
    weight: int
    text: str
    options: tuple[Option, ...]
    exposure_title: str
    why: str
    action: str
    help: str = ""

    def option(self, option_id):
        for opt in self.options:
            if opt.id == option_id:
                return opt
        return None


@dataclass(frozen=True)
class Questionnaire:
    version: str
    areas: tuple[Area, ...]
    questions: tuple[Question, ...]
    area_priority: tuple[str, ...]

    def area(self, area_id):
        return next(a for a in self.areas if a.id == area_id)

    def question(self, question_id):
        return next((q for q in self.questions if q.id == question_id), None)

    def questions_in(self, area_id):
        return [q for q in self.questions if q.area == area_id]


def _opts(good, partial, bad):
    return (
        Option("buena", good, GOOD),
        Option("parcial", partial, PARTIAL),
        Option("mala", bad, BAD),
        Option("nolose", "No lo sé", UNKNOWN),
    )


AREAS_2026_1 = (
    Area(
        "A",
        "Correo y phishing",
        "Un correo fraudulento que alguien se cree puede acabar en un pago desviado o en una "
        "cuenta robada.",
    ),
    Area(
        "B",
        "Contraseñas y accesos",
        "Con una sola contraseña robada, alguien puede entrar en el correo y hablar en nombre "
        "de tu empresa.",
    ),
    Area(
        "C",
        "Copias de seguridad",
        "Sin copias que funcionen, un borrado o un ransomware se traduce en días sin poder "
        "facturar.",
    ),
    Area(
        "D",
        "Pagos y fraude del CEO",
        "Un cambio de cuenta o una orden urgente sin verificar puede desviar un pago entero.",
    ),
    Area(
        "E",
        "Equipos y actualizaciones",
        "Un equipo sin actualizar o sin protección es la vía más sencilla para que un problema "
        "se extienda.",
    ),
    Area(
        "F",
        "Datos de clientes y RGPD",
        "Los datos de tus clientes son su confianza: perderlos o exponerlos tiene consecuencias "
        "legales y comerciales.",
    ),
    Area(
        "G",
        "Proveedores y continuidad",
        "Saber a quién llamar y qué recuperar primero marca la diferencia entre horas y días "
        "de parada.",
    ),
)

QUESTIONS_2026_1 = (
    # --- A. Correo y phishing ---
    Question(
        id="A1",
        area="A",
        weight=2,
        text="En los últimos 12 meses, ¿tu equipo ha recibido formación o avisos para reconocer "
        "correos fraudulentos?",
        options=_opts("Sí, al menos una vez en el último año", "Hace más de un año", "Nunca"),
        exposure_title="Equipo sin formación frente al phishing",
        why="El phishing (correos que se hacen pasar por alguien de confianza) es la puerta de "
        "entrada más habitual a fraudes y robos de cuentas.",
        action="Haz una sesión corta de 30 minutos con ejemplos reales de correos fraudulentos y "
        "repítela cada año.",
    ),
    Question(
        id="A2",
        area="A",
        weight=2,
        text="¿El correo de la empresa tiene activadas las protecciones contra suplantación y "
        "spam (por ejemplo SPF, DKIM y DMARC en tu dominio)?",
        help="Son tres ajustes del dominio que impiden que otros envíen correos en tu nombre. "
        "Si no te suenan, «No lo sé» es una respuesta válida.",
        options=_opts(
            "Sí, lo configuró un técnico y está revisado",
            "Usamos la configuración que venía por defecto",
            "No",
        ),
        exposure_title="Dominio de correo fácil de suplantar",
        why="Sin estas protecciones, alguien puede enviar correos que parecen venir de tu "
        "empresa a clientes y proveedores.",
        action="Pide a tu proveedor de IT que configure y compruebe SPF, DKIM y DMARC en tu "
        "dominio.",
    ),
    Question(
        id="A3",
        area="A",
        weight=1,
        text="Si alguien recibe un correo sospechoso, ¿sabe a quién avisar y qué hacer?",
        options=_opts("Sí, hay una persona o un canal definido", "Depende de la persona", "No"),
        exposure_title="Nadie sabe qué hacer ante un correo sospechoso",
        why="Un aviso a tiempo evita que el mismo engaño funcione con otra persona del equipo.",
        action="Define una persona de referencia y una regla sencilla: ante la duda, no se hace "
        "clic y se avisa.",
    ),
    # --- B. Contraseñas y accesos ---
    Question(
        id="B1",
        area="B",
        weight=3,
        text="¿El correo y las herramientas en la nube piden un segundo factor (código o app en "
        "el móvil) al iniciar sesión?",
        options=_opts("Sí, en todas las cuentas", "Solo en algunas", "En ninguna"),
        exposure_title="Cuentas sin doble factor",
        why="Con una sola contraseña robada, alguien puede entrar en el correo y suplantar a la "
        "empresa.",
        action="Activa el doble factor en todas las cuentas de correo y nube, empezando por las "
        "de dirección y administración.",
    ),
    Question(
        id="B2",
        area="B",
        weight=2,
        text="¿Cómo se guardan las contraseñas en la empresa?",
        options=_opts(
            "Con un gestor de contraseñas",
            "Cada persona a su manera",
            "En una hoja compartida, en papel o en el navegador sin control",
        ),
        exposure_title="Contraseñas sin gestionar",
        why="Las contraseñas repetidas o compartidas en hojas son la forma más fácil de perder "
        "el control de los accesos.",
        action="Implanta un gestor de contraseñas para todo el equipo y elimina las hojas "
        "compartidas.",
    ),
    Question(
        id="B3",
        area="B",
        weight=2,
        text="Cuando alguien deja la empresa, ¿se le retiran todos los accesos el mismo día?",
        options=_opts(
            "Sí, siempre, con una lista de comprobación",
            "Normalmente, pero sin un procedimiento fijo",
            "No, a veces tardamos o se nos olvida",
        ),
        exposure_title="Accesos que no se retiran",
        why="Una cuenta activa de alguien que ya no está es un acceso que nadie vigila.",
        action="Crea una lista de bajas con todas las herramientas y revísala el mismo día de la "
        "salida.",
    ),
    # --- C. Copias de seguridad ---
    Question(
        id="C1",
        area="C",
        weight=3,
        text="¿Con qué frecuencia se hacen copias de los datos importantes?",
        options=_opts(
            "A diario y de forma automática",
            "Semanalmente o de forma manual",
            "No se hacen copias",
        ),
        exposure_title="Copias de seguridad insuficientes",
        why="Sin copias recientes, un ransomware (un programa que bloquea tus archivos para "
        "pedir un rescate) o un borrado puede dejarte días sin poder trabajar.",
        action="Programa copias automáticas diarias de los datos críticos.",
    ),
    Question(
        id="C2",
        area="C",
        weight=3,
        text="¿Hay al menos una copia fuera de la oficina o desconectada de la red?",
        options=_opts(
            "Sí",
            "Solo en la nube sincronizada, sin versión separada",
            "No, todo está en el mismo sitio",
        ),
        exposure_title="Todas las copias en el mismo sitio",
        why="Un ransomware cifra también las copias a las que puede llegar.",
        action="Guarda una copia desconectada o inmutable (que no se puede modificar) fuera de "
        "la red principal.",
    ),
    Question(
        id="C3",
        area="C",
        weight=2,
        text="En el último año, ¿habéis probado a recuperar datos desde una copia?",
        options=_opts("Sí, y funcionó", "Lo intentamos una vez hace tiempo", "Nunca"),
        exposure_title="Copias que nunca se han probado",
        why="Muchas empresas descubren que sus copias no sirven justo cuando las necesitan.",
        action="Haz una prueba de recuperación de un archivo y de una carpeta completa cada "
        "trimestre.",
    ),
    # --- D. Pagos y fraude del CEO ---
    Question(
        id="D1",
        area="D",
        weight=3,
        text="Si un proveedor pide por correo cambiar su número de cuenta bancaria, ¿qué se hace?",
        options=_opts(
            "Se confirma por teléfono con un número que ya teníamos",
            "Depende de quién lo reciba",
            "Se cambia directamente",
        ),
        exposure_title="Cambios de cuenta sin verificar",
        why="Es una de las estafas más habituales y puede desviar pagos enteros a un tercero.",
        action="Confirma siempre por teléfono, con un número conocido, cualquier cambio de datos "
        "bancarios.",
    ),
    Question(
        id="D2",
        area="D",
        weight=2,
        text="¿Las transferencias por encima de cierto importe necesitan la aprobación de dos "
        "personas?",
        options=_opts("Sí", "Solo a veces", "No"),
        exposure_title="Pagos sin doble aprobación",
        why="Una sola persona engañada puede autorizar un pago fraudulento.",
        action="Exige doble aprobación en la banca online para pagos por encima de un importe "
        "que definas.",
    ),
    Question(
        id="D3",
        area="D",
        weight=2,
        text="¿Sabe el equipo qué hacer si alguien que dice ser el gerente pide un pago urgente "
        "y confidencial?",
        options=_opts("Sí, hay una regla clara y se ha explicado", "Más o menos", "No"),
        exposure_title="Equipo expuesto al fraude del CEO",
        why="La urgencia y la autoridad son la base de este fraude.",
        action="Establece y comunica que ningún pago urgente se hace sin confirmarlo en persona "
        "o por teléfono.",
    ),
    # --- E. Equipos y actualizaciones ---
    Question(
        id="E1",
        area="E",
        weight=2,
        text="¿Los ordenadores y el software se actualizan de forma automática?",
        options=_opts(
            "Sí, en todos los equipos",
            "En algunos",
            "No, se actualiza cuando alguien se acuerda",
        ),
        exposure_title="Equipos sin actualizar",
        why="Muchos ataques aprovechan fallos ya corregidos en equipos sin actualizar.",
        action="Activa las actualizaciones automáticas del sistema y del navegador en todos los "
        "equipos.",
    ),
    Question(
        id="E2",
        area="E",
        weight=1,
        text="¿Todos los equipos tienen antivirus o protección gestionada activa?",
        options=_opts(
            "Sí, gestionada de forma centralizada",
            "Sí, pero cada equipo por su cuenta",
            "No en todos",
        ),
        exposure_title="Protección desigual en los equipos",
        why="Basta un equipo desprotegido para que un problema se extienda.",
        action="Asegúrate de que todos los equipos tienen protección activa y revisada.",
    ),
    Question(
        id="E3",
        area="E",
        weight=1,
        text="¿Los portátiles tienen el disco cifrado y se bloquean con contraseña?",
        options=_opts("Sí, todos", "Algunos", "No"),
        exposure_title="Portátiles sin cifrar",
        why="Un portátil perdido sin cifrar expone todos los datos que contiene.",
        action="Activa el cifrado de disco (BitLocker o FileVault) y el bloqueo automático en "
        "todos los portátiles.",
    ),
    # --- F. Datos de clientes y RGPD ---
    Question(
        id="F1",
        area="F",
        weight=2,
        text="¿Sabéis dónde están guardados los datos de clientes (carpetas, nube, correo) y "
        "quién puede verlos?",
        options=_opts(
            "Sí, está documentado y los permisos están revisados",
            "Más o menos",
            "No",
        ),
        exposure_title="Datos de clientes sin control de acceso",
        why="No puedes proteger lo que no sabes dónde está ni quién puede verlo.",
        action="Haz un inventario sencillo de dónde están los datos de clientes y revisa quién "
        "tiene acceso.",
    ),
    Question(
        id="F2",
        area="F",
        weight=1,
        text="¿Cómo se envían documentos con datos sensibles a clientes (nóminas, impuestos, "
        "contratos)?",
        options=_opts(
            "Por un portal o enlace seguro con acceso controlado",
            "Por correo con el archivo protegido con contraseña",
            "Por correo como adjunto normal",
        ),
        exposure_title="Documentos sensibles enviados sin protección",
        why="Un correo mal dirigido o una cuenta comprometida expone esos documentos.",
        action="Usa un portal o enlaces con acceso controlado para enviar documentos sensibles.",
    ),
    Question(
        id="F3",
        area="F",
        weight=1,
        text="¿Tenéis registro de actividades de tratamiento y contratos firmados con los "
        "proveedores que tratan datos personales?",
        options=_opts("Sí, al día", "Algo hay, pero no está actualizado", "No"),
        exposure_title="Documentación RGPD incompleta",
        why="Ante un incidente, la falta de documentación agrava las consecuencias.",
        action="Actualiza el registro de tratamientos y firma contratos de encargado con tus "
        "proveedores.",
    ),
    # --- G. Proveedores y continuidad ---
    Question(
        id="G1",
        area="G",
        weight=2,
        text="Si mañana no pudierais acceder a vuestros sistemas, ¿sabríais cuántos días "
        "podríais seguir trabajando y a quién llamar?",
        options=_opts(
            "Sí, está pensado y escrito",
            "Tenemos una idea, pero no está escrita",
            "No",
        ),
        exposure_title="Sin plan ante una parada",
        why="Sin un plan, una parada de horas puede convertirse en días de actividad perdidos.",
        action="Escribe en una página a quién llamar, qué es lo primero que hay que recuperar y "
        "cómo seguir trabajando mientras tanto.",
    ),
    Question(
        id="G2",
        area="G",
        weight=1,
        text="Si tenéis proveedor de IT, ¿está acordado por escrito qué hace y en cuánto tiempo "
        "responde ante un incidente?",
        options=_opts("Sí", "Hay acuerdo, pero no por escrito", "No, o no tenemos proveedor"),
        exposure_title="Sin respuesta acordada ante incidentes",
        why="En un incidente, cada hora sin saber quién actúa cuesta dinero.",
        action="Acuerda por escrito con tu proveedor de IT qué hace y en cuánto tiempo responde.",
    ),
)

QUESTIONNAIRES = {
    "2026.1": Questionnaire(
        version="2026.1",
        areas=AREAS_2026_1,
        questions=QUESTIONS_2026_1,
        area_priority=("A", "D", "C", "B", "E", "F", "G"),
    ),
}

CURRENT_VERSION = "2026.1"


def get_questionnaire(version=CURRENT_VERSION):
    return QUESTIONNAIRES[version]


# Respuestas de la tarjeta «Ejemplo» de Inicio (asesoría de 25 personas). Un test comprueba
# que el motor da 68, nivel alto, y las exposiciones D1, C2 y B1.
EXAMPLE_ANSWERS = {
    "A1": "parcial",
    "A2": "parcial",
    "A3": "parcial",
    "B1": "mala",
    "B2": "parcial",
    "B3": "parcial",
    "C1": "parcial",
    "C2": "mala",
    "C3": "mala",
    "D1": "mala",
    "D2": "mala",
    "D3": "parcial",
    "E1": "parcial",
    "E2": "parcial",
    "E3": "parcial",
    "F1": "parcial",
    "F2": "mala",
    "F3": "parcial",
    "G1": "parcial",
    "G2": "parcial",
}
