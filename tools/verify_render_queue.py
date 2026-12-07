import bpy,sys,tempfile,time,os,json
import fork_render_queue as q
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=1;sc.cycles.device='CPU';sc.render.resolution_x=16;sc.render.resolution_y=16;sc.render.threads_mode='FIXED';sc.render.threads=1
sc.render.image_settings.file_format='PNG'
# Shot range must not invent a camera or treat arbitrary markers as shots.
m=sc.timeline_markers.new('Test shot',frame=10);m['fork_shot']=True;m['fork_end']=12;m.camera=sc.camera
sc.frame_set(11);assert q._shot_range(sc)==(10,12)
sc.frame_set(13)
try:q._shot_range(sc);raise AssertionError('Out-of-range shot accepted')
except ValueError:pass
sc.frame_set(11);m.camera=None
try:q._shot_range(sc);raise AssertionError('Missing-camera shot accepted')
except ValueError:pass
sc.timeline_markers.remove(m);sc.frame_set(1)
original_path=bpy.data.filepath;original_frame=sc.frame_current
out=tempfile.mkdtemp(prefix='queue-output-')
job=q._add(bpy.context,1,2,100,out)
assert bpy.data.filepath==original_path and sc.frame_current==original_frame
q._control(job,'PAUSE');job['status']='QUEUED'
def wait_status(want,limit=60):
 end=time.monotonic()+limit
 while time.monotonic()<end:
  q._tick()
  if job['status'] in want:return job['status']
  if job['status']=='FAILED':raise AssertionError(open(os.path.join(job['folder'],'render.log')).read()[-4000:])
  time.sleep(.1)
 raise AssertionError((job['status'],open(os.path.join(job['folder'],'render.log')).read()[-1000:]))
assert wait_status({'PAUSED'})=='PAUSED';assert not job['done']
q._control(job,'RESUME');assert wait_status({'DONE'})=='DONE'
with open(os.path.join(job['folder'],'progress.json')) as f:assert json.load(f)['engine']=='CYCLES'
for f in (1,2):
 p=os.path.join(job['output'],'frame_%06d.png'%f);assert os.path.getsize(p)>0
 image=bpy.data.images.load(p);assert tuple(image.size)==(16,16)
# Clear first process before launch second job.
while q.PROCESS:q._tick();time.sleep(.1)
job=q._add(bpy.context,3,3,100,out);q._control(job,'PAUSE');job['status']='QUEUED'
assert wait_status({'PAUSED'})=='PAUSED'
q._control(job,'CANCEL');assert job['status']=='CANCELLED'
q._tick();q._control(job,'RETRY');assert wait_status({'DONE'})=='DONE'
while q.PROCESS:q._tick();time.sleep(.1)
assert job['done']==[3]
assert bpy.data.filepath==original_path and sc.frame_current==original_frame
# Actual renderer failure and retry after fixing the destination.
job=q._add(bpy.context,4,4,100,out)
good=job['output'];bad=os.path.join(out,'not-a-directory')
with open(bad,'w') as f:f.write('blocked')
with open(os.path.join(job['folder'],'job.json')) as f:config=json.load(f)
config['output']=bad;q._atomic(os.path.join(job['folder'],'job.json'),config)
assert wait_status({'FAILED'})=='FAILED'
assert job['error']
while q.PROCESS:q._tick();time.sleep(.1)
config['output']=good;q._atomic(os.path.join(job['folder'],'job.json'),config)
q._control(job,'RETRY');assert wait_status({'DONE'})=='DONE'
while q.PROCESS:q._tick();time.sleep(.1)
assert job['done']==[4]
# Launcher failures remain actionable failures, not an unhandled timer crash.
job=q._add(bpy.context,5,5,100,out)
original_launch=q._launch
def bad_launch(job):raise OSError('Injected launcher failure')
q._launch=bad_launch;q._tick();q._launch=original_launch
assert job['status']=='FAILED' and 'could not start' in job['error']
q._control(job,'RETRY');assert wait_status({'DONE'})=='DONE'
while q.PROCESS:q._tick();time.sleep(.1)
print('QUEUE_ACTUAL_BACKGROUND_2FRAME_PAUSE_RESUME_CANCEL_RETRY_OK',flush=True)

# An unavailable renderer must fail before writing any substituted-engine frame.
job=q._add(bpy.context,6,6,100,out)
config_path=os.path.join(job['folder'],'job.json')
with open(config_path) as f:config=json.load(f)
config['engine']='UNAVAILABLE_TEST_ENGINE';q._atomic(config_path,config)
assert wait_status({'FAILED'})=='FAILED'
assert not job['done'] and not os.path.exists(os.path.join(job['output'],'frame_000006.png'))
while q.PROCESS:q._tick();time.sleep(.1)
print('QUEUE_EXACT_CYCLES_ENGINE_AND_UNAVAILABLE_ENGINE_NO_FALLBACK_OK',flush=True)

# Worker launch disables .blend embedded scripts even if parent preferences trust them.
job=q._add(bpy.context,7,7,100,out)
captured=[]
real_popen=q.subprocess.Popen
def probe_popen(args,**kwargs):
 captured.append(args)
 raise OSError('Launch argument probe')
q.subprocess.Popen=probe_popen
try:q._tick()
finally:q.subprocess.Popen=real_popen
assert job['status']=='FAILED' and captured
args=captured[0]
assert '--disable-autoexec' in args and args.index('--disable-autoexec')<args.index(job['snapshot'])
print('QUEUE_CHILD_EMBEDDED_SCRIPT_EXECUTION_DISABLED_EXPLICITLY_OK',flush=True)
