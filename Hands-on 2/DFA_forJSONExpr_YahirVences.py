import re

# (DFA) como tabla de transiciones
transitions = {
    0:  { '{': 1 },
    1:  { 'STRING_ALPHA': 2 },  # clave raiz alfabetica
    2:  { ':': 3 },
    3:  { '[': 4 },
    4:  { '{': 5, ']': 14 },    # -- inicio de objeto o arreglo vacio
    5:  { '"firstName"': 6 },
    6:  { ':': 7 },
    7:  { 'STRING_ALNUM': 8 },
    8:  { ',': 9 },
    9:  { '"lastName"': 10 },
    10: { ':': 11 },
    11: { 'STRING_ALNUM': 12 },
    12: { '}': 13 },
    13: { ',': 4, ']': 14 },
    14: { '}': 15 }
}

final_state = 15

# Tokenizador
def tokenize(json_str):
    tokens = []
    delimiters = ['{','}',':','[',']',',']
    i = 0
    first_string = True  # -- se asume que la primer cadena entre comillas es la raiz

    while i < len(json_str): # -- recorrer cada caracter
        # ESPACIO
        if json_str[i].isspace():
            i += 1 # -- avance
            continue # -- (ignorar espacios)

        # DELIMITADORES
        if json_str[i] in delimiters: # -- reconocer si el caracter es un delimitador
            tokens.append(json_str[i]) # -- agregar como token
            i += 1

        # COMILLAS
        elif json_str[i] == '"': # -- obtencion de caracteres entre comillas
            j = i+1
            while j < len(json_str) and json_str[j] != '"':
                j += 1
            if j >= len(json_str):
                raise ValueError("Comilla sin cerrar")
            value = json_str[i:j+1] # -- value = "caracteres"

            # -- Claves fijas : si value (cadena) es una de estas -> token fijo
            if value in ['"firstName"', '"lastName"']:
                tokens.append(value)

            # -- Clave raiz: la primera cadena entre comillas despues de abrir '{'
            elif first_string:
                if re.fullmatch(r'"[A-Za-z]+"', value): # -- verifica que cumpla (alfabetico) y agrega token
                    tokens.append("STRING_ALPHA")
                else:
                    raise ValueError("Clave raíz inválida: " + value) # -- invalido no cumple (alfabetico)
                first_string = False

            # -- Valores alfanumericos
            elif re.fullmatch(r'"[A-Za-z][A-Za-z0-9]*"', value): # -- verifica que cumpla (alfanumerico) y agrega token
                tokens.append("STRING_ALNUM")
            else:
                raise ValueError("Token inválido: " + value) # -- cualquier value = "caracteres" que no cumpla
            
            i = j+1 # -- avance luego de comilla de cierre

        else:
            raise ValueError("Carácter inválido: " + json_str[i]) # -- si no entra en las categorias (espacio, delimitador, comillas)
         
    return tokens # -- devuelve la lista completa de tokens

# Verificador/simulacion del DFA 
def validate(json_str):
    try:
        tokens = tokenize(json_str) # tokenizar previo
        #print(tokens)
    except ValueError as e:
        print("Error de tokenización:", e)
        return False

    state = 0
    for t in tokens:
        if t in transitions[state]: # -- transitions[state] = subdiccionario, si t esta en el subdiccionario. 
            state = transitions[state][t] # -- acceso al valor de la clave t en el subdiccionario para actualizar state
        else:
            print(f"Error: token '{t}' no esperado en estado {state}")
            return False

    return state == final_state

# Prueba
json_ok = '''
    {
        "employees":[
            {"firstName":"John", "lastName":"Doe"},
            {"firstName":"Anna", "lastName":"Smith"},
            {"firstName":"Peter", "lastName":"Jones"}
        ] 
    }
'''

json_error = '''
    {
        "empleados":[
            {"firstName":"John", "lastName":"Doe"}
            {"firstName":"Anna", "lastName":"Smith"}
        ]
    }
    '''

print("JSON valido:", validate(json_ok))       
#print("JSON inválido:", validate(json_error)) 
