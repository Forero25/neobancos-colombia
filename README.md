# Si Nubank fuera colombiano

Nubank lo fundó un colombiano, David Vélez, pero nació en Brasil y tiene su sede allí. Este proyecto pregunta
qué dejó de ganar la economía colombiana por eso, separando lo que se puede medir de lo que solo se puede acotar.

## Los cuatro canales

1. **PIB directo.** El valor agregado que una sede en Bogotá habría producido (remuneración, utilidad antes de
   impuestos y depreciación), y los años en que Colombia no tuvo un neobanco de escala (2013 en Brasil frente
   a 2021 en Colombia). Se presenta bruto y neto del desplazamiento de bancos locales.
2. **Ingreso nacional, no solo PIB.** Dónde se quedan las utilidades y quién es dueño del capital.
3. **Competencia bancaria.** Qué pasó con tasas y márgenes de los bancos colombianos cuando llegó Nu
   (tarjeta en 2021, cuenta de ahorro en 2024), con un estudio de eventos por banco.
4. **Ecosistema e inversión extranjera.** Rappi como el caso real de un unicornio con sede en Colombia:
   empresas fundadas por exempleados e inversión extranjera directa en el sector.

## Primer entregable: "Las cuentas de un Nubank colombiano"

Los estados financieros de Nu Holdings (CIK 1691493) se bajan de los datos XBRL públicos de SEC EDGAR en GitHub
Actions. [`datos/edgar.py`](datos/edgar.py) extrae, por año fiscal, gasto de personal, utilidad antes de
impuestos y depreciación y amortización; [`analisis/valor_agregado.py`](analisis/valor_agregado.py) suma el valor
agregado por el método del ingreso. Todo número publicado sale de ese código.

## Lo que este proyecto no hace

- No dice que Nubank habría nacido en Colombia: es un contrafactual para dimensionar, no una historia alternativa.
- No cuenta la valoración bursátil como pérdida del PIB: la valoración no es producción.
- No acusa a bancos ni a reguladores; describe condiciones y mide efectos con sus límites.
- No usa información privada de ninguna empresa: solo reportes públicos y estadísticas oficiales.

## Datos y licencias

- SEC EDGAR, datos XBRL (dominio público, Estados Unidos). Se identifica cada petición con un User-Agent, como
  exige la SEC.
- Por venir: DANE (cuentas nacionales), Superintendencia Financiera (tasas por entidad), Banco de la República
  (inversión extranjera directa por actividad). Se cita la fuente en cada tabla.
