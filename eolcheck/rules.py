from datetime import date, timedelta


def status(eol_from: date | None, today: date, notice_days: int) -> str:
    ## "ok" si aucune fin de vie n'est annoncée
    if eol_from is None:
        return "ok"
    ## "eol" si la fin de vie tombe aujourd('hui ou avant,'
    if eol_from <= today:
        return "eol"
    ## expiration dans N jours (N = notice_days, ex : 90j)
    if eol_from <= today + timedelta(days=notice_days):
        return "soon"
    ## no soucyy
    return "ok"
