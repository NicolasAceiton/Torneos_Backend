from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from torneos.models import Liga, Equipo, Jugador, Partido

# nombre liga -> (pais, equipos)
LIGAS = {
    "Premier League": ("Inglaterra", ["Manchester City", "Arsenal", "Liverpool", "Manchester United"]),
    "LaLiga": ("España", ["Real Madrid", "Barcelona", "Atlético Madrid", "Sevilla"]),
    "Serie A": ("Italia", ["Inter de Milán", "AC Milan", "Juventus", "Napoli"]),
    "Bundesliga": ("Alemania", ["Bayern Múnich", "Bayer Leverkusen", "Borussia Dortmund", "RB Leipzig"]),
    "Ligue 1": ("Francia", ["PSG", "Mónaco", "Marsella", "Lyon"]),
    "Champions League": ("Europa", ["Real Madrid", "Manchester City", "Bayern Múnich", "PSG"]),
    "Liga Chilena": ("Chile", ["Colo-Colo", "U. de Chile", "U. Católica", "Cobreloa"]),
}

# plantilla de ejemplo para Real Madrid (liga LaLiga)
PLANTILLA_REAL = [
    ("Thibaut Courtois", "ARQ", 33, 1), ("Antonio Rüdiger", "DEF", 32, 22),
    ("Dani Carvajal", "DEF", 34, 2), ("Éder Militão", "DEF", 28, 3),
    ("Jude Bellingham", "MED", 23, 5), ("Fede Valverde", "MED", 28, 8),
    ("Vinícius Júnior", "DEL", 26, 7), ("Kylian Mbappé", "DEL", 27, 9),
]


class Command(BaseCommand):
    help = "Carga datos de ejemplo (ligas, equipos, jugadores y partidos)."

    def handle(self, *args, **options):
        Partido.objects.all().delete()
        Jugador.objects.all().delete()
        Equipo.objects.all().delete()
        Liga.objects.all().delete()

        ahora = timezone.now()
        for nombre, (pais, equipos) in LIGAS.items():
            liga = Liga.objects.create(nombre=nombre, pais=pais)
            objs = [Equipo.objects.create(nombre=n, liga=liga) for n in equipos]

            # 2 partidos por liga: uno finalizado y uno pendiente
            Partido.objects.create(
                liga=liga, equipo_local=objs[0], equipo_visitante=objs[1],
                estado="FIN", fecha=ahora - timedelta(days=3),
                goles_local=2, goles_visitante=1,
            )
            Partido.objects.create(
                liga=liga, equipo_local=objs[2], equipo_visitante=objs[3],
                estado="PEN", fecha=ahora + timedelta(days=2),
            )

            if nombre == "LaLiga":
                real = objs[0]
                for n, pos, edad, num in PLANTILLA_REAL:
                    Jugador.objects.create(nombre=n, equipo=real, posicion=pos,
                                           edad=edad, numero_camiseta=num)

        self.stdout.write(self.style.SUCCESS(
            f"Seed listo: {Liga.objects.count()} ligas, {Equipo.objects.count()} equipos, "
            f"{Jugador.objects.count()} jugadores, {Partido.objects.count()} partidos."))
