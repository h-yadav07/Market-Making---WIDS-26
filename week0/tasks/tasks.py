"""
Week 0 tasks ✍️

Do warmup.py first! Then fill in every function marked  # TODO. Replace the `raise NotImplementedError` line with your code.
Check your work any time with:   pytest week0
A failing test tells you what's wrong, so read its message. Stuck? Ask in the group!
"""

import numpy as np


# ---------- Task 1: quotes ----------

def mid_price(bid, ask):
    """Return the halfway point between bid and ask.

    Example: mid_price(400, 450) -> 425.0
    """
    return bid + (ask-bid)/2


def spread(bid, ask):
    """Return the gap between ask and bid.

    Example: spread(400, 450) -> 50
    """
    return ask-bid


# ---------- Task 2: a price simulator ----------

def random_walk(n_steps, start=100.0, step_size=1.0, seed=None):
    """Simulate a price that moves up or down by `step_size` each step, 50/50.

    Returns a NumPy array of length n_steps + 1 that starts at `start`.

    Use this random number generator so results are repeatable with a seed:
        rng = np.random.default_rng(seed)
    Hint: rng.choice([...], size=...) and np.cumsum are your friends.

    Example: random_walk(3, start=100) might give [100, 101, 100, 99]
    """
    rng = np.random.default_rng(seed)
    changes = rng.choice([step_size,step_size*-1],size = n_steps)
    output = np.full((n_steps+1,),start,dtype=float)
    output[1:]+=np.cumsum(changes)
    return output


# ---------- Task 3: your first market maker ----------

def simulate_market_maker(prices, half_spread, trade_prob, seed=None):
    """Simulate a very simple market maker and return (pnl, inventory).

    At every step t:
      1. Quote around the current price:
            bid = prices[t] - half_spread
            ask = prices[t] + half_spread
      2. Draw u = rng.random()  (use rng = np.random.default_rng(seed), created once at the start)
            - if u < trade_prob:            a seller hits your bid  -> you BUY 1 at bid
            - elif u < 2 * trade_prob:      a buyer lifts your ask  -> you SELL 1 at ask
            - otherwise:                    nobody trades
      3. Record:
            inventory[t] = how many units you hold now (start at 0)
            pnl[t]       = cash + inventory[t] * prices[t]   (cash starts at 0)

    Returns two NumPy arrays, each the same length as `prices`.
    """
    rng = np.random.default_rng(seed)
    total_steps = len(prices)
    cash = 0
    pnl = np.zeros(total_steps)
    inventory = np.zeros(total_steps)
    for t in range(total_steps):
        u = rng.random()
        if u < trade_prob:
            bid = prices[t] - half_spread
            cash-=bid
            if t==0:
                inventory[t]+=1
            else:
                inventory[t]=inventory[t-1]+1
            pnl[t]= cash + inventory[t]*prices[t]
        elif u < 2*trade_prob:
            ask = prices[t] + half_spread
            cash+=ask
            if t==0:
               inventory[t]-=1
            else:
                inventory[t]=inventory[t-1]-1
            pnl[t]= cash + inventory[t]*prices[t]
        else:
            if t==0 :
                inventory[t]=0
            else:
                inventory[t]=inventory[t-1]
            pnl[t] = cash + inventory[t]*prices[t]
            
    return (pnl,inventory)