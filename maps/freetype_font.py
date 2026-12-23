import ctypes as C,cairocffi as cairo
_c={}
def face(p):
    if p in _c:return _c[p]
    ft=C.CDLL('libfreetype.so.6');ca=C.CDLL('libcairo.so.2');l=C.c_void_p();ft.FT_Init_FreeType(C.byref(l));f=C.c_void_p();assert ft.FT_New_Face(l,p.encode(),0,C.byref(f))==0
    ca.cairo_ft_font_face_create_for_ft_face.restype=C.c_void_p;ca.cairo_ft_font_face_create_for_ft_face.argtypes=[C.c_void_p,C.c_int];q=ca.cairo_ft_font_face_create_for_ft_face(f,0)
    _c[p]=cairo.FontFace._from_pointer(cairo.ffi.cast('cairo_font_face_t *',q),False);return _c[p]
