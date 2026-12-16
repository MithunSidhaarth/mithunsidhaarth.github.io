# shared: flush geometry, floor, camera, light groups, render. expects CAM=(loc,rot,lens), GROUPS, FLOOR(optional material fn), FOC, FST
for k,b_ in B.items():
    if not b_.n: continue
    me=bpy.data.meshes.new(k); me.from_pydata(np.concatenate(b_.v).tolist(),[],b_.f); me.update(); ob=bpy.data.objects.new(k,me); me.materials.append(M[k]); sc.collection.objects.link(ob)
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co; co.location=CAM[0]; co.rotation_euler=CAM[1]; cam.lens=CAM[2]; cam.clip_start=.02; cam.clip_end=1500; cam.dof.use_dof=FST>0; cam.dof.focus_distance=FOC; cam.dof.aperture_fstop=max(FST,.1); cam.dof.aperture_blades=9
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=S; cy.use_denoising=False; cy.max_bounces=globals().get('MB',6); cy.diffuse_bounces=3; cy.glossy_bounces=4; cy.transmission_bounces=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.sample_clamp_indirect=6; cy.volume_bounces=0; cy.volume_step_rate=3; cy.pixel_filter_type='BLACKMAN_HARRIS'; cy.filter_width=1.5; cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.film_transparent=globals().get('TRANSP',False)
sc.render.resolution_x,sc.render.resolution_y=W,H; vl=sc.view_layers[0]; vl.use_pass_normal=True; vl.use_pass_object_index=True; vl.cycles.denoising_store_passes=True
for n_ in GROUPS: vl.lightgroups.add(name=n_)
s_=sc.render.image_settings
if hasattr(s_,'media_type'): s_.media_type='MULTI_LAYER_IMAGE'
s_.file_format='OPEN_EXR_MULTILAYER'; s_.color_depth='16'; sc.render.filepath=out
bpy.ops.render.render(write_still=True)
