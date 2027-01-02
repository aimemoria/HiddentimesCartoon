"""The finished Short: shots in story order (cuts.py holds every camera)"""
from cuts import CUTS as _C
_d={c[0]:c for c in _C}
ORDER='stare drown fog always walks ring sees drink good just salt smile s_open p_cross w_bess p_ring i_ring1 i_ring2 w_wife i_sings w_nine p_more i_watch two dripA i_not w_no i_careful w_so p_kill i_hands horn w_turn r_ina r_will r_walk r_count r_turn r_eleven r_home r_dawn h_live h_turned h_tea h_knew h_gone h_smile cottage'.split()
CUTS=[_d[n] for n in ORDER]
