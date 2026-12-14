import pandas as pd


def player_history(daily, player, day):
    return daily.loc[(daily.Name == player) & (daily.Date <= day)].sort_values('Date')


def review_grid(review, players, tests):
    grid = pd.DataFrame('Missing', index=sorted(set(players)), columns=tests)
    grid.index.name = 'Player'
    flags = {}
    for row in review.rename(columns={'Baseline dates': 'Count'}).itertuples():
        if pd.isna(row.Z):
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
