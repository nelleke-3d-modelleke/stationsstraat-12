"""In de FreeCAD-Python-console: exec(open(__import__('os').path.expanduser('~/Programming/stationsstraat-12/scripts/inkleuren.py')).read())
Opent model/<NAAM>.FCStd, geeft elk object zijn kleur (eigenschap Kleur -> kleuren.json) en slaat op.
Staat de map ergens anders? Zet dan eerst MAP='/pad/naar/stationsstraat-12'."""
import FreeCAD as App, FreeCADGui as Gui, json, time
_t=time.time(); _N=globals().get('NAAM','Stationsstraat_12'); _D=_N; _R=globals().get('MAP') or __import__('os').path.expanduser('~/Programming/stationsstraat-12')
# een nog geopende oudere versie zou het net gebouwde bestand overschrijven: eerst sluiten en van schijf lezen
if _D in App.listDocuments():
    if Gui.getDocument(_D).Modified and not globals().get('WEGGOOIEN'): raise RuntimeError('%s heeft niet-opgeslagen wijzigingen: sla op of sluit het zelf'%_D)
    App.closeDocument(_D)
_d=App.openDocument(_R+'/model/%s.FCStd'%_N); print('open %.0fs'%(time.time()-_t))
_d.UndoMode=0; _K=json.load(open(_R+'/scripts/kleuren.json'))
for _o in _d.Objects:
    if not _o.isDerivedFrom('App::Link') and hasattr(_o,'Kleur'):
        _o.ViewObject.ShapeColor=tuple(_K[_o.Kleur]); _o.ViewObject.Visibility=not _o.Name.startswith('Def_')
        if _o.isDerivedFrom('Part::Feature'): _o.ViewObject.DisplayMode='Shaded'
for _o in _d.Objects:
    if _o.isDerivedFrom('App::Link'): _o.ViewObject.Visibility=True
    elif _o.Name.startswith('Groep_0'): _o.ViewObject.Visibility=False      # bibliotheek
for _g in _d.Objects:                                                     # stand 'C Rond 1910' staat uit; zet hem aan met de spatiebalk en zet dan 'B Nu' uit
    if _g.Name.startswith('Groep_') and hasattr(_g,'Group'): _g.ViewObject.Visibility=not _g.Name.startswith(('Groep_0','Groep_C'))
    if _g.Name.startswith('Groep_C'):
        for _o in _g.Group: _o.ViewObject.Visibility=False
print('kleur %.0fs'%(time.time()-_t))
_v=Gui.getDocument(_d.Name).ActiveView; _v.setCameraType('Perspective'); _v.viewIsometric(); _v.fitAll(); print('beeld %.0fs'%(time.time()-_t))
_d.save(); Gui.getDocument(_d.Name).Modified=False; print('opgeslagen %.0fs'%(time.time()-_t))
