from build import *
import subprocess
for a,lang in enumerate(['de','en']):
 p=Canvas('/tmp/'+lang+'.pdf',pagesize=(360,640))
 for k,j in enumerate([50,75,275,25,100,125,250,0,350,300]):
  bg(cream if k%2==0 else ink)
  color=ink if k%2==0 else cream
  line(105,names[a],34,'it',color)
  line(149,('FRAGE  ' if not a else 'QUESTION  ')+str(j+1)+'   /   365',12,'label',red if k%2==0 else pink)
  para(218,Q[j][a],22,292,'book',color)
  line(485,['Was würdest du antworten?','What would you say?'][a],19,'it',color)
  line(521,['25 Fragen gratis entdecken','Try 25 questions for free'][a],13,'label',red if k%2==0 else pink)
  p.showPage()
 p.save()
 for i,pg in enumerate(fitz.open('/tmp/'+lang+'.pdf')):
  pg.get_pixmap(matrix=fitz.Matrix(3,3)).save('media/'+lang+str(i)+'.png')
 subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','1/5','-i','media/'+lang+'%d.png','-t','15','-vf','scale=720:1280,fps=24','-pix_fmt','yuv420p','-preset','veryfast','media/'+lang+'.mp4'],check=True)
