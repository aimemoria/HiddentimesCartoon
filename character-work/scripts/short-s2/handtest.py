"""hand and sleeve close-ups in the posed actor. TAG=.. python3 handtest.py who K spp views"""
import re,sys
s=open('/root/s2/pose.py').read();s=s.replace("Z=np.load(who+TAG+'_rig.npz')","import hands2;hands2.apply(bpy.data.objects[who+'_body'],f'/root/s2/{who}{TAG}_rig.npz',who);Z=np.load(who+TAG+'_rig.npz')",1)
exec(compile(s,'pose','exec'))
