"""Tabelas do inventário e das mensagens de identificação do Mega Drive."""
import struct

def instalar(out,textos,slots):
    def lista(k):
        return [s.strip() for s in textos[k][1].split('|')]
    def gravar(addr,nomes,limite):
        raw=b''.join(s.translate(str.maketrans(slots)).encode('ascii')+b'\0' for s in nomes)
        if len(raw)>limite or any(len(s)>20 for s in nomes):
            raise ValueError('Nome de item longo demais: '+max(nomes,key=len))
        out[addr:addr+len(raw)]=raw

    tipos=['']+lista('d187')
    tipos += ['']*4
    tipos[6],tipos[7]=lista('d506')
    tipos[9],tipos[10]=lista('d513')
    tipos[13:16]=[tipos[9],tipos[10],tipos[6]]
    nomes=['']
    for i,s in enumerate(lista('d1d1'),1):
        tipo=out[0xcc4b+3*i]>>4
        base=tipos[tipo]
        if tipo and base and i not in (7,16,17,18,69):
            elo=' ' if i in (2,3,6,23,24,28,38,39,46,53,55,56,65,87,88) else ' de '
            if i==32 or i==91:elo=' do '
            nome=base+elo.upper()+s
            if len(nome)>19 and base=='PERGAMINHO':nome='PERG.'+elo.upper()+s
            if len(nome)>19:nome=base+' '+s
            if len(nome)>19:nome=s
            s=nome
        nomes.append(s)
    # As cinco ações são os índices 92 a 96 da mesma lista, sem preenchimento.
    acoes=[{'EQUIP':'EQUIPAR','VESTE':'VESTIR'}.get(x,x) for x in lista('d492')]
    gravar(0x24000,nomes+acoes,0x900)
    for tipo in (6,7,9,10):
        cores=['']
        for cor in lista('d4b0'):
            if tipo==9:cor={'VERMELHO':'VERMELHA','AMARELO':'AMARELA','PRETO':'PRETA','ROXO':'ROXA'}.get(cor,cor)
            cores.append(tipos[tipo]+' '+cor)
        gravar(0x24a00+tipo*256,cores,256)

    # Desvia a busca comum de strings. D6 é o índice, A6 aponta para a lista.
    # Na mochila a classe vem de A3. Nas mensagens é o argumento seguinte de A1.
    code=bytearray()
    labels={}
    refs=[]
    def emit(s):code.extend(bytes.fromhex(s))
    def mark(n):labels[n]=len(code)
    def branch(op,n):
        refs.append((len(code)+1,n))
        emit(op+'00')
    emit('bd fc 0000d1d0')
    branch('66','classe')
    emit('4df9 00024000')
    branch('60','buscar')
    mark('classe')
    emit('bdfc 0000d186')
    branch('67','vazio')
    emit('bdfc 0000d500')
    branch('66','cor')
    for cat in (6,7,9,10):
        emit(f'0c46 {cat:04x}')
        branch('67','vazio')
    branch('60','buscar')
    mark('vazio')
    emit('4df9 00024000 4e75')
    mark('cor')
    emit('bdfc 0000d4b0')
    branch('66','buscar')
    emit('2f00 7000 0caf 0000b8f8 0004')
    branch('66','mensagem')
    emit('102b 0003 e848')
    branch('60','tabela')
    mark('mensagem')
    emit('3011')
    mark('tabela')
    emit('0240 000f e148 4df9 00024a00 dcc0 201f')
    mark('buscar')
    emit('4a46 6f08 5346 4ef9 0000bd3a 4e75')
    for at,label in refs:struct.pack_into('b',code,at,labels[label]-at-1)
    out[0x24900:0x24900+len(code)]=code
    out[0xbd34:0xbd3a]=bytes.fromhex('4ef9 00024900')
