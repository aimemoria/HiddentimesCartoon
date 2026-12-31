cd /root/d7
(python3 pose.py w2 1 20 full0,full1,full2,bust > /tmp/st1.log 2>&1; python3 pose.py w2 1 20 front,side,back > /tmp/st2.log 2>&1; TAG=n0 python3 pose.py w2 1 20 front > /tmp/st3.log 2>&1) &
(python3 pose.py i3 1 20 full0,full1,full2,bust > /tmp/st4.log 2>&1; python3 pose.py i3 1 20 front > /tmp/st5.log 2>&1; TAG=n0 python3 pose.py i3 1 20 front > /tmp/st6.log 2>&1) &
wait; echo STILLS DONE > /tmp/st_done
