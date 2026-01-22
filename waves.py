import random
from enemies import EnemyBasic, EnemyFastTank, EnemyTank

def build_wave_queue(wave):

    #test
    #if wave == 1:
    #    return [EnemyBasic] * 30

    total = 9 + int(wave * 2.4)


    basic = int(total * 0.78)
    fast = int(total * ((wave - 5) * 0.035)) if wave >= 6 else 0
    tank = int(total * ((wave - 10) * 0.02)) if wave >= 11 else 0

    allocated = basic + fast + tank
    remaining = total - allocated
    basic += remaining

    queue = []
    queue += [EnemyBasic] * basic
    queue += [EnemyFastTank] * fast
    queue += [EnemyTank] * tank

    random.shuffle(queue)
    return queue
