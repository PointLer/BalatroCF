"""D1 opt-in public-information controller. Never used by historical protocols."""
from __future__ import annotations

from collections import Counter
from itertools import combinations
from math import comb
from .schemas import ActionSpec

VERSION = 'public_hand_heuristic_v2.0'
HAND_BASE = {'High Card':(5,1),'Pair':(10,2),'Two Pair':(20,2),'Three of a Kind':(30,3),
             'Straight':(30,4),'Flush':(35,4),'Full House':(40,4),'Four of a Kind':(60,7),
             'Straight Flush':(100,8),'Five of a Kind':(120,12),'Flush House':(140,14),'Flush Five':(160,16)}

def rank(card):
    r=str(card.get('value',{}).get('rank','0'))
    return {'A':14,'K':13,'Q':12,'J':11,'T':10}.get(r,int(r) if r.isdigit() else 0)

def chips(card):
    r=rank(card)
    return 11 if r==14 else min(r,10)

def public_state(state):
    # Hidden full deck and seeded run identity are not policy inputs.
    return {k:v for k,v in state.items() if k not in {'cards','seed','pseudorandom','rng'}}

def current_blind(state):
    blinds=state.get('blinds',{})
    for key,b in (blinds.items() if isinstance(blinds,dict) else enumerate(blinds)):
        if isinstance(b,dict) and b.get('status')=='CURRENT':return {'slot':key,**b}
    return {}

def classify(cards):
    ranks=[rank(c) for c in cards]; counts=Counter(ranks)
    groups=sorted(counts.values(),reverse=True)
    flush=len(cards)==5 and len({c.get('value',{}).get('suit') for c in cards})==1
    straight=len(cards)==5 and len(counts)==5 and (max(ranks)-min(ranks)==4 or set(ranks)=={14,2,3,4,5})
    if groups[0]==5:name='Flush Five' if flush else 'Five of a Kind'; scoring=set(counts)
    elif groups==[3,2]:name='Flush House' if flush else 'Full House'; scoring=set(counts)
    elif straight and flush:name='Straight Flush'; scoring=set(counts)
    elif groups[0]==4:name='Four of a Kind'; scoring={r for r,n in counts.items() if n==4}
    elif flush:name='Flush';scoring=set(counts)
    elif straight:name='Straight';scoring=set(counts)
    elif groups[0]==3:name='Three of a Kind';scoring={r for r,n in counts.items() if n==3}
    elif groups.count(2)==2:name='Two Pair';scoring={r for r,n in counts.items() if n==2}
    elif groups[0]==2:name='Pair';scoring={r for r,n in counts.items() if n==2}
    else:name='High Card';scoring={max(ranks)}
    return name,[i for i,c in enumerate(cards) if rank(c) in scoring]

def estimate(state, indices):
    hand=state['hand']['cards']; cards=[hand[i] for i in indices]
    name,scoring=classify(cards)
    level=state.get('hands',{}).get(name,{})
    base=HAND_BASE[name]; csum=float(level.get('chips',base[0])); mult=float(level.get('mult',base[1])); factor=1.
    unsupported=[]
    for i in scoring:
        c=cards[i]; flags=c.get('state',{})
        if isinstance(flags,dict) and flags.get('debuff'):continue
        csum+=chips(c)
        modifier=c.get('modifier',{})
        if modifier:unsupported.append('card_modifier:'+str(modifier))
    jokers=state.get('jokers',{}).get('cards',[])
    for joker in jokers:
        flags=joker.get('state',{})
        if isinstance(flags,dict) and flags.get('debuff'):continue
        key=joker.get('key','unknown')
        if key=='j_joker':mult+=4
        elif key=='j_half':mult+=20 if len(indices)<=3 else 0
        elif key=='j_banner':csum+=30*state.get('round',{}).get('discards_left',0)
        elif key=='j_abstract':mult+=3*len(jokers)
        elif key=='j_raised_fist':
            held=[chips(c) for i,c in enumerate(hand) if i not in indices]
            mult+=2*min(held) if held else 0
        elif key in {'j_greedy_joker','j_lusty_joker','j_wrathful_joker','j_gluttenous_joker'}:
            suit={'j_greedy_joker':'D','j_lusty_joker':'H','j_wrathful_joker':'S','j_gluttenous_joker':'C'}[key]
            mult+=3*sum(cards[i].get('value',{}).get('suit')==suit for i in scoring)
        elif key in {'j_jolly','j_zany','j_mad','j_crazy','j_droll','j_sly','j_wily','j_clever','j_devious','j_crafty'}:
            cnt=Counter(rank(c) for c in cards)
            pair=max(cnt.values())>=2;three=max(cnt.values())>=3;two=sum(n>=2 for n in cnt.values())>=2
            cond={'j_jolly':pair,'j_zany':three,'j_mad':two,'j_crazy':'Straight' in name,'j_droll':'Flush' in name,
                  'j_sly':pair,'j_wily':three,'j_clever':two,'j_devious':'Straight' in name,'j_crafty':'Flush' in name}[key]
            if cond:
                if key in {'j_jolly','j_zany','j_mad','j_crazy','j_droll'}:mult+={'j_jolly':8,'j_zany':12,'j_mad':10,'j_crazy':12,'j_droll':10}[key]
                else:csum+={'j_sly':50,'j_wily':100,'j_clever':80,'j_devious':100,'j_crafty':80}[key]
        else:unsupported.append(key)
    blind=current_blind(state)
    if blind.get('effect'):unsupported.append('blind_effect:'+blind['name'])
    return csum*mult*factor,name,tuple(indices[i] for i in scoring),sorted(set(unsupported))

class PublicHandHeuristic:
    version=VERSION
    def choose(self, raw_state):
        state=public_state(raw_state); phase=state.get('state')
        simple={'BLIND_SELECT':ActionSpec('select'),'ROUND_EVAL':ActionSpec('cash_out'),'SMODS_BOOSTER_OPENED':ActionSpec('pack',{'skip':True})}
        if phase in simple:return simple[phase],{'controller':VERSION}
        if phase!='SELECTING_HAND':raise ValueError('nonshop cannot handle '+str(phase))
        cards=state.get('hand',{}).get('cards',[]); n=len(cards)
        cap=min(5,int(state.get('hand',{}).get('highlighted_limit',5) or 5),n)
        count=sum(comb(n,k) for k in range(1,cap+1))
        if not count or count>4096:raise ValueError('public candidate limit exceeded or empty hand')
        candidates=[]
        for k in range(1,cap+1):
            for indices in combinations(range(n),k):
                score,name,scoring,unsupported=estimate(state,indices)
                candidates.append((score,indices,name,scoring,unsupported))
        best=min(candidates,key=lambda x:(-x[0],len(x[1]),x[1]))
        score,indices,name,scoring,unsupported=best
        rnd=state.get('round',{}); target=float(current_blind(state).get('score',0))
        remaining=max(0,target-float(rnd.get('chips',0))); hands=max(1,int(rnd.get('hands_left',1)))
        info={'controller':VERSION,'approx_score':score,'hand_type':name,'candidate_count':count,'unsupported_effects':unsupported,'remaining_target':remaining,'score_is_engine_exact':False}
        if score>=remaining or (name not in {'High Card','Pair'} and score>=remaining/hands):
            return ActionSpec('play',{'cards':list(indices)}),{**info,'reason':'clear_or_on_pace'}
        if int(rnd.get('discards_left',0))>0:
            keep=set(scoring)
            if name in {'High Card','Pair'}:
                draws=[]
                for suit in sorted({c.get('value',{}).get('suit','') for c in cards}):
                    suited=[i for i,c in enumerate(cards) if c.get('value',{}).get('suit')==suit]
                    if len(suited)>=4:draws.append((2,sum(chips(cards[i]) for i in suited),tuple(suited[:4])))
                for low in range(1,11):
                    wanted=set(range(low,low+5)); wanted={14 if r==1 else r for r in wanted}
                    found={}
                    for i,c in enumerate(cards):
                        if rank(c) in wanted and rank(c) not in found:found[rank(c)]=i
                    if len(found)==4:draws.append((1,sum(chips(cards[i]) for i in found.values()),tuple(sorted(found.values()))))
                if draws:keep=set(sorted(draws,key=lambda x:(-x[0],-x[1],x[2]))[0][2])
            discard=sorted((i for i in range(n) if i not in keep),key=lambda i:(chips(cards[i]),i))[:cap]
            if discard:return ActionSpec('discard',{'cards':sorted(discard)}),{**info,'reason':'draw_to_retained_pattern','kept_indices':sorted(keep)}
        return ActionSpec('play',{'cards':list(indices)}),{**info,'reason':'no_discard_resource_or_no_discard_candidate'}

class BlindEvents:
    """Observe both sides of RPC transitions; deduplicate round settlement."""
    def __init__(self):self.seen=set();self.events=[]
    def observe(self,before,action,after):
        b=current_blind(before); a=current_blind(after)
        kind=None; snap=None
        if action.action=='skip':kind='skipped_blind';snap=before
        # Settlement is counted once at the same transition as the frozen
        # full-game runner: ROUND_EVAL + cash_out. Entering ROUND_EVAL is not
        # itself another defeat event.
        elif before.get('state')=='ROUND_EVAL' and action.action=='cash_out':kind='defeated_blind';snap=before
        elif after.get('won') and not before.get('won'):kind='defeated_blind';snap=after
        elif after.get('state')=='GAME_OVER' and not after.get('won'):kind='natural_loss';snap=after
        if kind:
            blind=current_blind(snap) or b or a
            # Round identity is the stable engine key; the current-blind slot
            # can disappear between ROUND_EVAL and SHOP.
            key=(kind,snap.get('ante_num'),snap.get('round_num'))
            if key not in self.seen:
                self.seen.add(key);event={'event':kind,'event_id':str(key),'ante':snap.get('ante_num'),'round':snap.get('round_num'),'blind':blind,'round_state':snap.get('round',{})}
                self.events.append(event);return event
        return None
