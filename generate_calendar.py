from icalendar import Calendar
from datetime import datetime, date
import calendar
import re

# ===== SETTINGS =====
YEAR = 2026
MONTH = 2
# ====================

def latex_escape(text):
    return re.sub(r'([&_#%${}~^\\])', r'\\\1', text)

# Load ICS
with open("calendar.ics", "rb") as f:
    cal = Calendar.from_ical(f.read())

events_by_day = {}

for component in cal.walk():
    if component.name == "VEVENT":
        start = component.get("dtstart").dt

        # Normalize to date
        if isinstance(start, datetime):
            event_date = start.date()
        elif isinstance(start, date):
            event_date = start
        else:
            continue

        if event_date.year == YEAR and event_date.month == MONTH:
            day = event_date.day
            summary = latex_escape(str(component.get("summary")))
            events_by_day.setdefault(day, []).append(summary)

# Begin LaTeX file
with open("calendar.tex", "w") as tex:
    tex.write(r"\documentclass[a4paper,landscape]{article}" + "\n")
    tex.write(r"\usepackage[margin=1.5cm]{geometry}" + "\n")
    tex.write(r"\usepackage{array}" + "\n")
    tex.write(r"\usepackage{fontsize}" + "\n")
    tex.write(r"\begin{document}" + "\n")
    tex.write(r"\centering" + "\n")
    tex.write(f"\\Huge \\textbf{{{calendar.month_name[MONTH]} {YEAR}}}\n\n")
    tex.write(r"\vspace{1cm}" + "\n")

    tex.write(r"\renewcommand{\arraystretch}{2}" + "\n")
    tex.write(r"\begin{tabular}{|p{3.5cm}|p{3.5cm}|p{3.5cm}|p{3.5cm}|p{3.5cm}|p{3.5cm}|p{3.5cm}|}" + "\n")
    tex.write(r"\hline" + "\n")
    tex.write(r"\textbf{Mon} & \textbf{Tue} & \textbf{Wed} & \textbf{Thu} & \textbf{Fri} & \textbf{Sat} & \textbf{Sun} \\ \hline" + "\n")

    cal_matrix = calendar.monthcalendar(YEAR, MONTH)

    for week in cal_matrix:
        row_cells = []

        for day in week:
            if day == 0:
                cell = ""
            else:
                cell = f"\\textbf{{{day}}}"
                if day in events_by_day:
                    for event in events_by_day[day]:
                        cell += f"\\\\ \\footnotesize {event}"

            row_cells.append(cell)

        tex.write(" & ".join(row_cells))
        tex.write(r" \\ \hline" + "\n")

    tex.write(r"\end{tabular}" + "\n")
    tex.write(r"\end{document}")
