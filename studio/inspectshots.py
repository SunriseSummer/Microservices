from PIL import Image
import sys,math
a,b,c,n=map(int,sys.argv[1:])
buf=Image.new("RGB",(n*560,math.ceil((b-a+1)/n)*315))
for i in range(a,b+1):
 im=Image.open(f'work/{i:02}-{c if c!=4 else i%4}.jpg')
 buf.paste(im.resize((560,315)),((i-a)%n*560,(i-a)//n*315))
buf.save('work/check.jpg',quality=93)
