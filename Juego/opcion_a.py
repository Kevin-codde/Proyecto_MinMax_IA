"""Logica del juego de Opcion 1 : La Cripta del Nigromiante
   Duelo de 6 turnos PALADIN(persona,MIN) y el Nigromante(PNJ,MAX)

"""
#funciones del archivo base.py
from Juego.base import JuegoBase
from Juego.dados import PROB_D4 , prob_d6_al_menos , lanzar_d4 , lanzar_d6


#Constantes

PV_MAX_PALADIN = 12 
PV_MAX_NIGROMANTE = 11
REDUCCION_ESCUDO = 3
DANO_GOLPE = 6
UMBRAL_GOLPE = 4
ULTIMO_TURNO = 6

#Bono que usa el jugador Voraz por activar el escudo que no tenia.
BONO_ESCUDO = 1.5

#Acciones segun el dado
ACCIONES_D4 = ("Espada","Rayo","Poción","Drenar vida")
ACCIONES_D6 = ("Golpe sagrado","Maldición")

#Aplicar un ataque al objetivo

def _resolver_dano(pv_objetivo,escudo_objetivo,dano_bruto):
    
    
    #si el objetivo tiene escudo el daño se reduce
    if escudo_objetivo:
        dano_efectivo = max(0,dano_bruto - REDUCCION_ESCUDO)
        #Escudo consumido completamente al recibir el ataque
        escudo_nuevo = False 
    else:
        dano_efectivo = dano_bruto
        escudo_nuevo = escudo_objetivo
    
    pv_nuevo = max(0,pv_objetivo - dano_efectivo)
    return pv_nuevo,escudo_nuevo,dano_efectivo
    

#Reglas completas de la opcion 1

class CriptaNigromante(JuegoBase):
    
    nombre = "Opcion 1: La cripta del nigromante"
    
    def estado_inicial(self):
       # Turno 1, Paladin 12 PV, Nigromante 11 PV, sin escudos,
       # pocion y Drenar vida disponibles.
       
       return (1,PV_MAX_PALADIN,PV_MAX_NIGROMANTE,False,False,True,True)
    
    def es_terminal(self,estado):
        #Extraccion
        turno, pv_pal, pv_nig, _, _, _, _ = estado
        
        #Alguien murio
        if pv_pal <= 0 or pv_nig <= 0: 
          return True
               
        return turno > ULTIMO_TURNO
    
    #Valor desde el punto de vista del Nigromante
    def utilidad(self,estado):
        
        _, pv_pal, pv_nig, _, _, _, _ =  estado
        
        #Murio Paladin
        if pv_pal == 0: 
            return 1.0
        #Murio Nigromante
        if pv_nig == 0:
            return -1.0
        
        #Nadie murio y sin turnos, gana el de mayor PV
        
        if pv_nig > pv_pal:
            return 1.0
        if pv_nig < pv_pal:
            return -1.0
        
        return 0.0
    
    def es_turno_pnj(self,estado):
        turno = estado[0]
        #Turnos pares osea los turnos de Nigromante
        return turno % 2 == 0 
    
    #cuando el juego acaba no hay mas acciones
    def acciones_legales(self,estado):
        if self.es_terminal(estado):
            return []
        _,_,_, esc_pal, esc_nig, pocion, drenar = estado
        #Agregamos en el orden de la tabla
        acciones = []
        
        if self.es_turno_pnj(estado):
            # Tabla del Nigromante: 1 Rayo, 2 Maldicion, 3 Escudo, 4 Drenar vida.
            acciones.append("Rayo")
            acciones.append("Maldición")
            if not esc_nig:
                acciones.append("Escudo")
            if drenar:
                acciones.append("Drenar vida")
        else:
            #Tabla del paladin
            acciones.append("Espada")
            acciones.append("Golpe sagrado")
            if not esc_pal:
                acciones.append("Escudo")
            if pocion:
                acciones.append("Poción")
                
        return acciones

    #Ramas de azar + efecto de cada resultado
    
    def _ramas(self,accion):
        """
        Devuelve las ramas de azar de una accion como [(probabilidad, clave)].
        La "clave" identifica el resultado del dado:
          - acciones con d4  -> clave = la cara (1, 2, 3 o 4), prob 1/4 cada una.
          - acciones con d6  -> clave = True (acierta, 4 o mas) o False (falla).
                                Se AGRUPAN las 6 caras en solo 2 ramas.
          - acciones sin dado -> una sola rama (prob 1.0) con clave None.
        """
        if accion in ACCIONES_D4:
            return [(prob,cara) for cara, prob in PROB_D4]
        if accion in ACCIONES_D6:
            exito, fallo = prob_d6_al_menos(UMBRAL_GOLPE) #(3/6,3/6)
            return [(exito,True),(fallo,False)]
        return [(1.0,None)] #Escudo: sin dado
          

    def _aplicar(self,estado,accion,clave):
        
        turno, pv_pal, pv_nig , esc_pal, esc_nig , pocion , drenar = estado
        if accion == "Escudo":
            #Sin dado. Cada uno activa su propio escudo
             if self.es_turno_pnj(estado):
                 esc_nig = True
             else:
                 esc_pal = True
                 
        elif accion == "Espada":
            #Paladin ataca al Nigromante con d4 de dano (clave = cara del d4)
            pv_nig, esc_nig, _ = _resolver_dano(pv_nig, esc_nig, clave)
        
        elif accion == "Rayo":
            #Nigromante ataca al paladin con d4 de daño
            pv_pal, esc_pal, _ = _resolver_dano(pv_pal,esc_pal,clave)
        
        elif accion == "Poción":
            #Cura d4 + 2, sin pasar de 12pv. Gasta la pocion.
            pv_pal = min(PV_MAX_PALADIN,pv_pal + clave + 2)    
            pocion = False
        
        elif accion == "Drenar vida":
            #Dano d4 al Paladin, el nigromante cura el daño efectivo
            #(ya descontado el escudo), sin pasar de 11pv. Gasta Drenar
            pv_pal, esc_pal , dano_efectivo = _resolver_dano(pv_pal,esc_pal,clave)
            pv_nig = min(PV_MAX_NIGROMANTE, pv_nig + dano_efectivo)
            drenar = False
        
        elif accion == "Golpe sagrado":
            #Solo si el d6 acierta (clave True) hace 6 daño al nigromante
            #Si falla no pasa nada y el escudo rival no se gasta
            if clave:
                pv_nig, esc_nig , _ = _resolver_dano(pv_nig,esc_nig,DANO_GOLPE)
                
        elif accion == "Maldición":
            #Igual que golpe sagrado pero el nigromante hacia el paladin
            if clave:
                pv_pal, esc_pal , _ = _resolver_dano(pv_pal, esc_pal, DANO_GOLPE)
        
        else:
            raise ValueError("Acción desconocida en opcion 1" + str(accion))
        
        return (turno + 1 , pv_pal, pv_nig, esc_pal, esc_nig, pocion, drenar)
    
            
    def transiciones(self, estado, accion):
        """
        Nodo de AZAR: lista de (probabilidad, estado_siguiente) con la suma = 1.0.
        Si dos ramas dan el MISMO estado, se agrupan sumando probabilidades
        (por ejemplo: Espada contra un rival con escudo hace 0 de dano con
        d4 = 1, 2 o 3 -> las 3 ramas dan el mismo estado -> una rama de 3/4).
        """
        agrupadas = {}  # estado_siguiente -> probabilidad acumulada.
        for prob, clave in self._ramas(accion):
            siguiente = self._aplicar(estado, accion, clave)
            # .get(llave, 0.0) devuelve 0.0 si el estado aun no estaba en el dict.
            agrupadas[siguiente] = agrupadas.get(siguiente, 0.0) + prob
        # Pasamos el diccionario a lista de (prob, estado) (el orden se conserva).
        return [(prob, siguiente) for siguiente, prob in agrupadas.items()] 


    def aplicar_accion_real(self, estado, accion, rng):
            """Juega la accion de verdad: lanza el dado con rng y aplica las reglas."""
            if accion in ACCIONES_D4:
                dado = lanzar_d4(rng)
                clave = dado                    # En d4 la clave es la cara.
            elif accion in ACCIONES_D6:
                dado = lanzar_d6(rng)
                clave = dado >= UMBRAL_GOLPE    # True si saco 4 o mas.
            else:
                dado = None                     # Escudo: no se lanza nada.
                clave = None
            nuevo = self._aplicar(estado, accion, clave)
            return nuevo, self._describir(estado, nuevo, accion, dado)    
                
    def _describir(self, antes, despues, accion, dado):
            """Texto que explica que dado salio y que cambio entre `antes` y `despues`."""
            _, pal0, nig0, ep0, en0, _, _ = antes
            _, pal1, nig1, ep1, en1, _, _ = despues

            # Parte 1: el dado.
            if dado is None:
                texto = "Sin dado"
            elif accion in ACCIONES_D4:
                texto = "d4 = " + str(dado)
            elif dado >= UMBRAL_GOLPE:
                texto = "d6 = " + str(dado) + " (4 o más: acierta)"
            else:
                texto = "d6 = " + str(dado) + " (menos de 4: falla)"

            # Parte 2: los efectos, comparando los estados antes/despues.
            efectos = []
            if accion == "Escudo":
                efectos.append("activa su escudo")
            if pal1 != pal0:
                efectos.append("Paladín " + str(pal0) + " -> " + str(pal1) + " PV")
            if nig1 != nig0:
                efectos.append("Nigromante " + str(nig0) + " -> " + str(nig1) + " PV")
            if ep0 and not ep1:
                efectos.append("el escudo del Paladín se gasta (-3 al daño)")
            if en0 and not en1:
                efectos.append("el escudo del Nigromante se gasta (-3 al daño)")
            if not efectos:
                efectos.append("no cambia nada")
            return texto + ": " + "; ".join(efectos)         
                
        
    def puntaje_inmediato(self, estado, accion, es_pnj):
        """
        Valor ESPERADO e INMEDIATO de la accion para quien la juega
        (el voraz no mira turnos futuros):

            esperado( cambio en (PV_propio - PV_rival) ) + bono si activa escudo

        es_pnj=True  -> "propio" es el Nigromante.
        es_pnj=False -> "propio" es el Paladin.
        """
        _, pal0, nig0, _, _, _, _ = estado
        # Diferencia de vida ANTES de la accion, vista por quien juega.
        if es_pnj:
            dif_antes = nig0 - pal0
        else:
            dif_antes = pal0 - nig0

        total = 0.0
        # Recorremos cada rama de azar: sumamos probabilidad * valor de la rama.
        for prob, siguiente in self.transiciones(estado, accion):
            _, pal1, nig1, _, _, _, _ = siguiente
            if es_pnj:
                dif_despues = nig1 - pal1
            else:
                dif_despues = pal1 - nig1
            total += prob * (dif_despues - dif_antes)

        # Bono por activar un escudo (Escudo solo es legal si aun no lo tiene).
        if accion == "Escudo":
            total += BONO_ESCUDO
        return total    

        
    def formatear_estado(self, estado):
        turno, pv_pal, pv_nig, esc_pal, esc_nig, pocion, drenar = estado
        if self.es_terminal(estado):
            cabecera = "Turno " + str(min(turno, ULTIMO_TURNO)) + "/6 (partida terminada)"
        elif self.es_turno_pnj(estado):
            cabecera = "Turno " + str(turno) + "/6 - juega el Nigromante (PNJ)"
        else:
            cabecera = "Turno " + str(turno) + "/6 - juega el Paladín (tú)"
        # Convertimos los True/False en palabras para que se lea mejor.
        e_pal = "sí" if esc_pal else "no"
        e_nig = "sí" if esc_nig else "no"
        poc = "disponible" if pocion else "usada"
        dre = "disponible" if drenar else "usada"
        return (
            cabecera + "\n"
            + "  Paladín    : " + str(pv_pal) + "/" + str(PV_MAX_PALADIN) + " PV"
            + " | escudo: " + e_pal + " | poción: " + poc + "\n"
            + "  Nigromante : " + str(pv_nig) + "/" + str(PV_MAX_NIGROMANTE) + " PV"
            + " | escudo: " + e_nig + " | drenar vida: " + dre
        )  


