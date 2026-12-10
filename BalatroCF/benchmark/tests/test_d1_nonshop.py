from copy import deepcopy
from balatro_cf.nonshop_v2 import PublicHandHeuristic, BlindEvents, classify, estimate
from balatro_cf.schemas import ActionSpec

def card(rank,suit='H'):return {'value':{'rank':rank,'suit':suit},'state':{},'modifier':[]}
def state(cards):
    return {'state':'SELECTING_HAND','ante_num':1,'round_num':1,'hand':{'cards':cards},'round':{'chips':0,'hands_left':4,'discards_left':4},'blinds':{'small':{'status':'CURRENT','name':'Small Blind','score':300}},'hands':{},'jokers':{'cards':[]}}

def test_all_standard_hand_categories_and_wheel():
    assert classify([card(r,s) for r,s in zip(['A','2','3','4','5'],'HSDCH')])[0]=='Straight'
    assert classify([card(r) for r in ['A','K','Q','J','T']])[0]=='Straight Flush'
    assert classify([card(r,s) for r,s in zip(['K','K','K','7','7'],'HSDCH')])[0]=='Full House'
    assert classify([card(r,s) for r,s in zip(['K','K','7','7','2'],'HSDCH')])[0]=='Two Pair'

def test_enumeration_not_first_five_and_public_only():
    s=state([card('2','C'),card('4','D'),card('7','S')]+[card(r,'H') for r in ['T','J','Q','K','A']])
    a,_=PublicHandHeuristic().choose(s)
    assert a.action=='play' and a.arguments['cards']==[3,4,5,6,7]
    t=deepcopy(s);t.update(cards={'hidden_future':['K']},seed='secret',rng=123)
    assert PublicHandHeuristic().choose(t)==PublicHandHeuristic().choose(s)

def test_discards_retain_four_flush_then_play_without_resources():
    s=state([card(r,'H') for r in ['2','5','9','K']]+[card('3','D'),card('7','S'),card('J','C'),card('A','D')])
    a,meta=PublicHandHeuristic().choose(s)
    assert a.action=='discard' and a.arguments['cards']==[4,5,6,7]
    assert meta['kept_indices']==[0,1,2,3]
    s['round']['discards_left']=0
    assert PublicHandHeuristic().choose(s)[0].action=='play'

def test_public_hand_level_and_joker_change_score():
    s=state([card('K','H'),card('K','S')])
    v=estimate(s,(0,1))[0]
    s['hands']={'Pair':{'chips':100,'mult':10}}
    assert estimate(s,(0,1))[0]>v
    v=estimate(s,(0,1))[0];s['jokers']['cards']=[{'key':'j_joker'}]
    assert estimate(s,(0,1))[0]>v

def test_no_skip_and_shop_not_delegated_to_nonshop():
    assert PublicHandHeuristic().choose({'state':'BLIND_SELECT'})[0].action=='select'
    import pytest
    with pytest.raises(ValueError):PublicHandHeuristic().choose({'state':'SHOP'})

def test_win_count_observed_on_response_and_deduplicated_at_cashout():
    before=state([card('A')]);after=deepcopy(before);after['state']='ROUND_EVAL';after['round']['chips']=330
    ev=BlindEvents()
    assert ev.observe(before,ActionSpec('play'),after) is None
    assert ev.observe(after,ActionSpec('cash_out'),after)['event']=='defeated_blind'
    assert ev.observe(after,ActionSpec('cash_out'),after) is None
    shop=deepcopy(after);shop['state']='SHOP'
    assert ev.observe(after,ActionSpec('cash_out'),shop) is None
    assert len(ev.events)==1

def test_skip_not_win_and_natural_loss_separate():
    s=state([card('A')]);b=deepcopy(s);b['state']='BLIND_SELECT'
    ev=BlindEvents();assert ev.observe(b,ActionSpec('skip'),b)['event']=='skipped_blind'
    after=deepcopy(s);after['state']='GAME_OVER';after['won']=False
    assert ev.observe(s,ActionSpec('play'),after)['event']=='natural_loss'
    assert not any(x['event']=='defeated_blind' for x in ev.events)
