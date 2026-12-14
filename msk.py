import pandas as pd
import re

MARKERS = ('KTW','SLR','AKE','MHFAKE','Hip internal rotation')
RULES = 'KTW: amber >1 to 2 cm, red >2 cm. SLR, AKE, MHFAKE and hip internal rotation: amber 5–10°, red >10°. Drops use each limb’s mean from earlier dates in the season workbook.'


def marker_name(test):
    base = re.sub(r'[\s_–-]+(left|right|l|r)$', '', test.strip(), flags=re.I)
    key = re.sub('[^a-z0-9]', '', base.lower())
    if key in ('internalrot','internalrotation','hipinternalrot','hipir'):
        return MARKERS[-1]
    return next((m for m in MARKERS if m.lower().replace(' ', '') == key), None)


def response_status(test, value, average, z):
    marker = marker_name(test)
    if not marker:
        return 'Insufficient baseline' if pd.isna(z) else ('Review' if abs(z)>=1.5 else 'Within range')
    if pd.isna(value):
        return 'Missing'
    if pd.isna(average):
        return 'No history'
    drop = round(float(average-value),10)
    if marker == 'KTW':
        return 'Red' if drop>2 else 'Amber' if drop>1 else 'Green'
    return 'Red' if drop>10 else 'Amber' if drop>=5 else 'Green'



def player_history(daily, player, day):
    return daily.loc[(daily.Name == player) & (daily.Date <= day)].sort_values('Date')


def review_grid(review, players, tests):
    grid = pd.DataFrame('Missing', index=sorted(set(players)), columns=tests)
    grid.index.name = 'Player'
    flags = {}
    for row in review.rename(columns={'Baseline dates': 'Count'}).itertuples():
        if hasattr(row,'Status') and 'Within threshold' not in review.Status.values:
            status = row.Status
            if status in ('Amber','Red','Review'):
                flags[row.Player] = flags.get(row.Player, 0) + 1
        elif pd.isna(row.Z):
            status = 'Short history' if row.Count < 3 else 'No variation'
        elif abs(row.Z) >= 1.5:
            status = 'High' if row.Z > 0 else 'Low'
            flags[row.Player] = flags.get(row.Player, 0) + 1
        else:
            status = 'Within range'
        grid.at[row.Player, row.Test] = status
    return grid.loc[sorted(grid.index, key=lambda p: -flags.get(p, 0))]


def side_difference(history, right, left):
    result = history[['Date', right, left]].copy()
    result['Right minus left'] = result[right] - result[left]
    return result.sort_values('Date', ascending=False)
