Attribute VB_Name = "ArmarActuador30E"
' ArmarActuador_V3A30E - arma los actuadores V3A 30:1 con encoder de salida
' (hombro y codo) como ensamblajes nativos de SolidWorks.
'
' Lee ensamblaje_sw\colocaciones_v3a30e.csv (lo genera STEP\scripts\actuator_v3a30e.py) y:
'   1. convierte cada piezas\<Pieza>.STEP en ensamblaje_sw\piezas\<Pieza>.SLDPRT.
'      Si el SLDPRT ya existe NO se toca: las piezas compartidas con el brazo y
'      con el 30:1 (discos, leva, rodamientos, tornilleria) usan el mismo SLDPRT.
'   2. arma ensamblaje_sw\ActuadorHombro30E_V3A.SLDASM y
'      ensamblaje_sw\ActuadorCodo30E_V3A.SLDASM con cada componente fijo en su
'      colocacion. Los SLDASM referencian los SLDPRT.
'
' Piezas nuevas que convierte: Stator30E_V3A, OutputCarrier30E_V3A,
' AnilloPines30E_V3A, OutputFlange30E_V3A, BearingHousing30E_V3A,
' EngranajeSensor_V3A, PortaIman_V3A, SoporteSensor_V3A, Bearing684ZZ,
' Pin_4x16_ISO2338 e Iman_D6x2_5.
'
' Uso: guardar esta macro en esta carpeta (junto a piezas\ y ensamblaje_sw\).
'   Herramientas > Macro > Nueva, guardar como ArmarActuador_V3A30E.swp en esta carpeta,
'   en el editor VBA: Archivo > Importar archivo > ArmarActuador_V3A30E.bas,
'   borrar el modulo vacio que crea SolidWorks y ejecutar main.
'
' Volver a ejecutarla reemplaza los dos SLDASM y conserva los SLDPRT.
Option Explicit

Const CSV_NAME As String = "colocaciones_v3a30e.csv"

Dim swApp As SldWorks.SldWorks
Dim baseDir As String, outDir As String, partDir As String

Sub main()
    Set swApp = Application.SldWorks
    baseDir = swApp.GetCurrentMacroPathFolder & "\"
    outDir = baseDir & "ensamblaje_sw\"
    partDir = outDir & "piezas\"
    If Dir(outDir & CSV_NAME) = "" Then
        MsgBox "No encuentro " & outDir & CSV_NAME & vbCrLf & _
               "Corre actuator_v3a30e.py y guarda la macro en su carpeta (junto a piezas\)."
        Exit Sub
    End If
    If Dir(partDir, vbDirectory) = "" Then MkDir partDir

    Dim rows As Collection, asmNames As Collection, r As Variant, a As Variant
    Set rows = ReadRows(outDir & CSV_NAME)
    If rows.Count = 0 Then
        MsgBox "No hay filas en " & outDir & CSV_NAME & vbCrLf & _
               "Corre de nuevo el script de Python que lo genera.", vbExclamation
        Exit Sub
    End If
    Set asmNames = New Collection
    Dim seen As Object: Set seen = CreateObject("Scripting.Dictionary")
    For Each r In rows
        If Not seen.Exists("asm:" & r(0)) Then seen.Add "asm:" & r(0), True: asmNames.Add r(0)
    Next

    Dim busy As String
    busy = OpenConflicts(rows)
    If busy <> "" Then
        MsgBox "Hay documentos abiertos con el mismo nombre que piezas del actuador:" & busy & vbCrLf & _
               "SolidWorks no puede abrir dos archivos con el mismo nombre." & vbCrLf & _
               "Cerralos (Archivo > Cerrar todo) y volve a correr la macro."
        Exit Sub
    End If

    Dim existing As String
    For Each a In asmNames
        If Dir(outDir & a & ".SLDASM") <> "" Then existing = existing & vbCrLf & "  " & a & ".SLDASM"
    Next
    If existing <> "" Then
        If MsgBox("Se van a reemplazar:" & existing & vbCrLf & _
                  "Los cambios hechos en esos ensamblajes se pierden (las piezas no se tocan). Seguir?", _
                  vbYesNo + vbExclamation) <> vbYes Then Exit Sub
        For Each a In asmNames
            swApp.CloseDoc outDir & a & ".SLDASM"
        Next
    End If

    ' 1) piezas: STEP -> SLDPRT, solo las que faltan
    ' se prueban todas y al final se listan las que fallaron
    Dim made As Long, kept As Long, failed As String, why As String
    swApp.DocumentVisible False, swDocPART
    For Each r In rows
        If r(3) = "pieza" And Not seen.Exists("prt:" & r(2)) Then
            seen.Add "prt:" & r(2), True
            If Dir(partDir & r(2) & ".SLDPRT") <> "" Then
                kept = kept + 1
            Else
                why = ImportPart(CStr(r(2)))
                If why = "" Then made = made + 1 Else failed = failed & vbCrLf & "  " & r(2) & ": " & why
            End If
        End If
    Next
    If failed <> "" Then
        swApp.DocumentVisible True, swDocPART
        MsgBox "Piezas importadas: " & made & ", existentes: " & kept & vbCrLf & _
               "No se pudieron convertir:" & failed & vbCrLf & vbCrLf & _
               "No se armaron los ensamblajes. Las piezas convertidas quedan guardadas.", vbExclamation
        Exit Sub
    End If

    ' 2) ensamblajes en orden del CSV
    For Each a In asmNames
        If Not BuildAssembly(CStr(a), rows) Then
            swApp.DocumentVisible True, swDocPART
            Exit Sub
        End If
    Next
    swApp.DocumentVisible True, swDocPART

    MsgBox "Listo." & vbCrLf & _
           "Piezas importadas: " & made & ", existentes sin cambios: " & kept & vbCrLf & _
           "Ensamblajes: " & asmNames.Count & " en " & outDir
End Sub

Function ReadRows(path As String) As Collection
    ' Lee el archivo entero y corta por LF: Line Input no reconoce LF solo y
    ' leeria todo el CSV (guardado con LF por git) como una unica linea.
    Dim f As Integer, txt As String, lines() As String, i As Long
    Set ReadRows = New Collection
    f = FreeFile
    Open path For Binary Access Read As #f
    txt = Space$(LOF(f))
    Get #f, , txt
    Close #f
    txt = Replace(txt, vbCr, "")
    lines = Split(txt, vbLf)
    For i = 1 To UBound(lines)
        If Len(Trim(lines(i))) > 0 Then ReadRows.Add Split(lines(i), ",")
    Next
End Function

Function BaseName(fileName As String) As String
    ' nombre de archivo sin carpeta ni extension
    Dim b As String
    b = Mid(fileName, InStrRev(fileName, "\") + 1)
    If InStrRev(b, ".") > 0 Then b = Left(b, InStrRev(b, ".") - 1)
    BaseName = LCase(b)
End Function

Function OpenConflicts(rows As Collection) As String
    ' Documentos abiertos con el nombre de un componente pero desde otra carpeta.
    ' Los importados sin guardar (restos de una corrida fallida) se cierran.
    Dim docs As Variant, d As Variant, r As Variant, p As String, msg As String
    docs = swApp.GetDocuments
    If IsEmpty(docs) Then Exit Function
    For Each d In docs
        p = d.GetPathName
        For Each r In rows
            If p = "" Then
                If BaseName(d.GetTitle) = LCase(r(2)) Then
                    swApp.CloseDoc d.GetTitle
                    Exit For
                End If
            ElseIf BaseName(p) = LCase(r(2)) And LCase(p) <> LCase(CompPath(r)) Then
                msg = msg & vbCrLf & "  " & p
                Exit For
            End If
        Next
    Next
    OpenConflicts = msg
End Function

Function CompPath(r As Variant) As String
    If r(3) = "pieza" Then
        CompPath = partDir & r(2) & ".SLDPRT"
    Else
        CompPath = outDir & r(2) & ".SLDASM"
    End If
End Function

Function ArrayData(r As Variant) As Variant
    ' Val usa siempre punto decimal, sin importar la configuracion regional
    Dim d(15) As Double, i As Integer
    For i = 0 To 8
        d(i) = Val(UCase(r(4 + i)))
    Next
    For i = 0 To 2
        d(9 + i) = Val(UCase(r(13 + i))) / 1000#     ' mm -> m
    Next
    d(12) = 1#
    ArrayData = d
End Function

Function ImportPart(partName As String) As String
    ' Devuelve "" si convirtio el STEP, o el motivo de la falla.
    Dim stepPath As String, importData As Object, errs As Long, warns As Long
    Dim doc As SldWorks.ModelDoc2, target As String
    stepPath = baseDir & "piezas\" & partName & ".STEP"
    target = partDir & partName & ".SLDPRT"
    Set importData = swApp.GetImportFileData(stepPath)
    Set doc = swApp.LoadFile4(stepPath, "r", importData, errs)
    If doc Is Nothing Then
        ImportPart = "no se pudo importar el STEP (error " & errs & ")"
        Exit Function
    End If
    If doc.GetType <> swDocPART Then
        ImportPart = "se importo como ensamblaje; desactiva 'Importar varios cuerpos como piezas' en Opciones > Importar"
        swApp.CloseDoc doc.GetTitle
        Exit Function
    End If
    If Not doc.Extension.SaveAs(target, swSaveAsCurrentVersion, swSaveAsOptions_Silent, Nothing, errs, warns) Then
        ' segundo intento con la llamada vieja, que devuelve su propio codigo
        Dim code As Long
        code = doc.SaveAs3(target, swSaveAsCurrentVersion, swSaveAsOptions_Silent)
        If code <> 0 Or Dir(target) = "" Then
            ImportPart = "no se pudo guardar (error " & errs & ", aviso " & warns & ", SaveAs3 " & code & _
                         ", cuerpos " & BodyCount(doc) & ", titulo '" & doc.GetTitle & "'" & _
                         ", solo lectura " & doc.IsOpenedReadOnly & ")"
            swApp.CloseDoc doc.GetTitle
            Exit Function
        End If
    End If
    swApp.CloseDoc doc.GetPathName
End Function

Function BodyCount(doc As SldWorks.ModelDoc2) As Long
    Dim part As SldWorks.PartDoc, bodies As Variant
    Set part = doc
    bodies = part.GetBodies2(swAllBodies, False)
    If Not IsEmpty(bodies) Then BodyCount = UBound(bodies) + 1
End Function

Function OpenComponent(path As String) As SldWorks.ModelDoc2
    Dim doc As SldWorks.ModelDoc2, errs As Long, warns As Long, t As Long
    Set doc = swApp.GetOpenDocumentByName(path)
    If doc Is Nothing Then
        If LCase(Right(path, 7)) = ".sldprt" Then t = swDocPART Else t = swDocASSEMBLY
        Set doc = swApp.OpenDoc6(path, t, swOpenDocOptions_Silent, "", errs, warns)
    End If
    If doc Is Nothing Then MsgBox "No pude abrir " & path & " (error " & errs & ")"
    Set OpenComponent = doc
End Function

Function BuildAssembly(asmName As String, rows As Collection) As Boolean
    Dim r As Variant, c As Variant, errs As Long, warns As Long
    ' AddComponent5 necesita cada componente abierto en memoria
    For Each r In rows
        If r(0) = asmName Then
            If OpenComponent(CompPath(r)) Is Nothing Then Exit Function
        End If
    Next

    Dim doc As SldWorks.ModelDoc2, asm As SldWorks.AssemblyDoc
    Set doc = swApp.NewDocument(swApp.GetUserPreferenceStringValue(swDefaultTemplateAssembly), 0, 0, 0)
    If doc Is Nothing Then
        MsgBox "No hay plantilla de ensamblaje por defecto (Opciones > Plantillas predeterminadas)."
        Exit Function
    End If
    Set asm = doc

    Dim mu As SldWorks.MathUtility, comp As SldWorks.Component2, comps As New Collection
    Set mu = swApp.GetMathUtility
    For Each r In rows
        If r(0) = asmName Then
            Set comp = asm.AddComponent5(CompPath(r), swAddComponentConfigOptions_CurrentSelectedConfig, _
                                         "", False, "", 0, 0, 0)
            If comp Is Nothing Then
                MsgBox "No pude insertar " & CompPath(r) & " en " & asmName
                Exit Function
            End If
            comp.Transform2 = mu.CreateTransform(ArrayData(r))
            comps.Add comp
        End If
    Next

    doc.ClearSelection2 True
    For Each c In comps
        c.Select4 True, Nothing, False
    Next
    asm.FixComponent
    doc.ClearSelection2 True
    doc.ForceRebuild3 False
    doc.ShowNamedView2 "*Isometric", 7
    doc.ViewZoomtofit2

    ' SaveReferenced: sin esto, una pieza con cambios pendientes cancela el guardado en silencio
    Dim target As String, opts As Long, code As Long
    target = outDir & asmName & ".SLDASM"
    opts = swSaveAsOptions_Silent Or swSaveAsOptions_SaveReferenced
    If Not doc.Extension.SaveAs(target, swSaveAsCurrentVersion, opts, Nothing, errs, warns) Then
        code = doc.SaveAs3(target, swSaveAsCurrentVersion, opts)
        If code <> 0 Or Dir(target) = "" Then
            MsgBox "No pude guardar " & target & vbCrLf & _
                   "error " & errs & ", aviso " & warns & ", SaveAs3 " & code & vbCrLf & _
                   "componentes con cambios sin guardar:" & DirtyComponents(comps), vbExclamation
            Exit Function
        End If
    End If
    BuildAssembly = True
End Function

Function DirtyComponents(comps As Collection) As String
    Dim c As Variant, m As SldWorks.ModelDoc2, seen As Object, msg As String
    Set seen = CreateObject("Scripting.Dictionary")
    For Each c In comps
        Set m = c.GetModelDoc2
        If Not m Is Nothing Then
            If m.GetSaveFlag And Not seen.Exists(m.GetTitle) Then
                seen.Add m.GetTitle, True
                msg = msg & vbCrLf & "  " & m.GetTitle
            End If
        End If
    Next
    If msg = "" Then msg = " ninguno"
    DirtyComponents = msg
End Function
