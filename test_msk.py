import pandas as pd
from msk import player_history, review_grid, side_difference


def test_review():
    review = pd.DataFrame({'Player': ['B']*5, 'Test': list('abcde'),
                           'Z': [1.5,-1.5,None,None,1.49], 'Baseline dates':[3,3,2,4,3]})
    grid = review_grid(review, ['A','B'], list('abcde'))
    assert list(grid.index) == ['B','A']
    assert grid.loc['B'].tolist() == ['High','Low','Short history','No variation','Within range']
    assert grid.loc['A'].eq('Missing').all()
    assert review_grid(review.iloc[:0], ['A'], ['a']).iloc[0,0] == 'Missing'


def test_history():
    data = pd.DataFrame(dict(Name=list('AAAB'), Date=[1,2,3,1], R=[3,2,1,1], L=[1,None,3,2]))
    history = player_history(data,'A',2)
    result = side_difference(history,'R','L')
    assert result.Date.tolist() == [2,1]
    assert pd.isna(result.iloc[0,-1]) and result.iloc[1,-1] == 2
