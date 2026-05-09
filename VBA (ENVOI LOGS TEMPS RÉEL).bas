Sub SendEventToSOC(actionName As String)
    Dim http As Object
    Set http = CreateObject("MSXML2.XMLHTTP")
    Dim json As String
    json = "{""user_id"":" & currentUserID & ",""action"":""" & actionName & """,""ip"":""" & userIP & """,""country"":""" & userCountry & """}"
    http.Open "POST","http://localhost:6789",False
    http.setRequestHeader "Content-Type","application/json"
    http.Send json
End Sub