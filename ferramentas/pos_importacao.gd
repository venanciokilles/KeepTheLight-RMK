@tool
extends EditorScenePostImport
## Troca cada material do Blender pelo material de mesmo nome em res://materiais.
## Vidros e chamas vêm num objeto separado (_vidro) e não fazem sombra.

const SEM_SOMBRA := ["relva", "junco"]

func _post_import(cena: Node) -> Object:
	_visitar(cena)
	return cena

func _visitar(no: Node) -> void:
	if no is MeshInstance3D and no.mesh:
		var malha: Mesh = no.mesh
		for i in malha.get_surface_count():
			var nome := ""
			if malha is ArrayMesh: nome = malha.surface_get_name(i)
			var velho := malha.surface_get_material(i)
			if velho and velho.resource_name != "": nome = velho.resource_name
			var caminho := "res://materiais/%s.tres" % nome
			if ResourceLoader.exists(caminho): malha.surface_set_material(i, load(caminho))
			else: push_warning("Sem material: %s (%s)" % [nome, no.name])
		if String(no.name).ends_with("_fios") and malha.get_surface_count() > 0 and malha.surface_get_material(0) and malha.surface_get_material(0).resource_path.get_file() in ["barba_cinza.tres", "cilios.tres"]: no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF # a barba não pode apagar a si mesma
		if String(no.name).ends_with("_vidro"): no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for s in SEM_SOMBRA:
			if String(no.name).begins_with(s): no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for f in no.get_children(): _visitar(f)
