# =============================================================================
# BPMN 2.0 Builder - Versión Optimizada SIN Cruces de Líneas
# =============================================================================
# Solución completa para evitar superposiciones y cruces
# =============================================================================

from xml.sax.saxutils import escape as _xml_esc
from typing import List, Dict, Any, Optional, Tuple
import streamlit as st
import streamlit.components.v1 as components
from json import dumps as _jdumps


# =============================================================================
# UTILIDADES BÁSICAS
# =============================================================================

def _esc(s: Any) -> str:
    """Escapar caracteres especiales XML"""
    return _xml_esc(str(s or ""))


def _id(prefix: str, i: int) -> str:
    """Generar ID único"""
    return f"{prefix}_{i}"


def _dim_for(kind: str) -> Tuple[int, int]:
    """Dimensiones para cada tipo de elemento BPMN"""
    dimensions = {
        "startEvent": (36, 36),
        "endEvent": (36, 36),
        "intermediateThrowEvent": (36, 36),
        "intermediateCatchEvent": (36, 36),
        "boundaryEvent": (36, 36),
        "exclusiveGateway": (60, 60),
        "task": (200, 110),
        "userTask": (200, 110),
        "serviceTask": (200, 110),
        "sendTask": (200, 110),
        "receiveTask": (200, 110),
        "subProcess": (220, 130),
    }
    return dimensions.get(kind, (180, 100))


# =============================================================================
# CLASE HELPER PARA GESTIÓN DE POSICIONES
# =============================================================================

class BPMNLayoutManager:
    """Gestor de layout para evitar cruces de líneas"""
    
    def __init__(self, activities: List[Dict], decisions: List[Dict], use_lanes: bool):
        self.activities = activities
        self.decisions = decisions
        self.use_lanes = use_lanes
        
        # Configuración de espaciado (más compacto para mejor zoom)
        self.X0 = 150
        self.Y0 = 150
        self.DX = 300  # Espaciado horizontal optimizado
        self.DY = 250  # Espaciado vertical optimizado
        self.LANE_PADDING = 70
        
        # Estructuras de datos
        self.positions = {}  # {element_id: (x, y, w, h)}
        self.lane_map = {}   # {responsible: lane_index}
        self.lane_y_positions = {}  # {lane_index: y_position}
        
    def assign_lanes(self) -> Dict[str, int]:
        """Asignar índices de lane a cada responsable"""
        responsibles = []
        for a in self.activities:
            resp = a.get("responsible") or "Sin asignar"
            if resp not in responsibles:
                responsibles.append(resp)
        
        for idx, resp in enumerate(responsibles):
            self.lane_map[resp] = idx
            self.lane_y_positions[idx] = self.Y0 + idx * self.DY
        
        return self.lane_map
    
    def position_activities(self):
        """Posicionar todas las actividades"""
        # Start Event
        self.positions["StartEvent_1"] = (self.X0 - 120, self.Y0, 36, 36)
        
        # Actividades
        for i, act in enumerate(self.activities, 1):
            x = self.X0 + self.DX * i
            
            resp = act.get("responsible") or "Sin asignar"
            lane_idx = self.lane_map.get(resp, 0)
            y = self.lane_y_positions.get(lane_idx, self.Y0) + self.LANE_PADDING
            
            w, h = _dim_for("userTask" if not act.get("automated") else "serviceTask")
            self.positions[act["id"]] = (x, y, w, h)
        
        # End Event
        max_x = self.X0 + self.DX * max(1, len(self.activities))
        self.positions["EndEvent_1"] = (max_x + 120, self.Y0, 36, 36)
    
    def position_gateways(self):
        """Posicionar gateways entre elementos"""
        for i, gw in enumerate(self.decisions, 1):
            gw_id = gw.get("id") or _id("Gateway", i)
            incoming_id = gw.get("incoming")
            branches = gw.get("branches", [])
            
            if incoming_id and incoming_id in self.positions:
                src_x, src_y, src_w, src_h = self.positions[incoming_id]
                
                # Calcular Y promedio de los targets
                target_ys = []
                for branch in branches:
                    target_id = branch.get("target")
                    if target_id and target_id in self.positions:
                        _, t_y, _, t_h = self.positions[target_id]
                        target_ys.append(t_y + t_h // 2)
                
                # Posición del gateway
                gw_x = src_x + src_w + 150  # Entre source y targets
                gw_y = sum(target_ys) // len(target_ys) - 30 if target_ys else src_y
                
                self.positions[gw_id] = (gw_x, gw_y, 60, 60)
    
    def get_waypoints(self, source_id: str, target_id: str) -> List[Tuple[int, int]]:
        """Calcular waypoints para una conexión sin cruces"""
        if source_id not in self.positions or target_id not in self.positions:
            return [(100, 100), (200, 200)]
        
        sx, sy, sw, sh = self.positions[source_id]
        tx, ty, tw, th = self.positions[target_id]
        
        # Puntos de conexión
        start_x = sx + sw
        start_y = sy + sh // 2
        end_x = tx
        end_y = ty + th // 2
        
        waypoints = [(start_x, start_y)]
        
        # Diferencias
        dx = end_x - start_x
        dy = abs(end_y - start_y)
        
        # Estrategia según geometría
        if dy > 120:
            # Gran diferencia vertical: ruta en Z
            mid1_x = start_x + 80
            mid2_x = end_x - 80
            
            waypoints.append((mid1_x, start_y))
            waypoints.append((mid1_x, end_y))
            waypoints.append((mid2_x, end_y))
            
        elif dy > 60:
            # Diferencia moderada: ruta en L
            mid_x = start_x + dx // 2
            waypoints.append((mid_x, start_y))
            waypoints.append((mid_x, end_y))
            
        elif dx < 0:
            # Línea hacia atrás: ruta externa
            offset_y = -100 if start_y > end_y else 100
            waypoints.append((start_x + 50, start_y))
            waypoints.append((start_x + 50, start_y + offset_y))
            waypoints.append((end_x - 50, end_y + offset_y))
            waypoints.append((end_x - 50, end_y))
        
        waypoints.append((end_x, end_y))
        return waypoints


# =============================================================================
# BUILDER PRINCIPAL
# =============================================================================

def build_bpmn_xml_advanced(
    *,
    activities: List[Dict[str, Any]],
    flows: Optional[List[Dict[str, str]]] = None,
    pool_name: str = "Proceso",
    use_lanes: bool = True,
    decisions: Optional[List[Dict[str, Any]]] = None,
    timers: Optional[List[Dict[str, Any]]] = None,
    messages: Optional[List[Dict[str, Any]]] = None,
    subprocesses: Optional[List[Dict[str, Any]]] = None,
    add_di: bool = True,
    show_times: bool = True,
) -> str:
    """
    Generar XML BPMN 2.0 con layout optimizado sin cruces
    """
    # Inicializar
    flows = flows or []
    decisions = decisions or []
    timers = timers or []
    messages = messages or []
    subprocesses = subprocesses or []
    
    act_by_id = {a["id"]: a for a in activities}
    
    # Preparar etiquetas
    for a in activities:
        a.setdefault("compact_name", a.get("name") or f"Tarea {a['id']}")
        label = a["compact_name"]
        
        if show_times and a.get("time_standard"):
            label += f"\n⏱ {a['time_standard']:.0f} min"
        elif show_times and a.get("time_avg"):
            label += f"\n⏱ ~{a['time_avg']:.0f} min"
        
        a["label"] = label
    
    # Inicializar layout manager
    layout = BPMNLayoutManager(activities, decisions, use_lanes)
    layout.assign_lanes()
    layout.position_activities()
    layout.position_gateways()
    
    # ==========================================================================
    # GENERAR XML
    # ==========================================================================
    
    out = []
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append('<definitions xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL"')
    out.append('  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"')
    out.append('  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"')
    out.append('  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"')
    out.append('  id="Definitions_1" targetNamespace="http://example.com/bpmn">')
    
    # Collaboration
    collab_id = "Collab_1"
    proc_id = "Process_1"
    out.append(f'  <collaboration id="{collab_id}">')
    out.append(f'    <participant id="Participant_1" processRef="{proc_id}" name="{_esc(pool_name)}"/>')
    out.append('  </collaboration>')
    
    # Process
    out.append(f'  <process id="{proc_id}" isExecutable="false">')
    
    # Lanes
    lane_ids = {}
    if use_lanes:
        out.append('    <laneSet id="LaneSet_1">')
        
        resp_map = {}
        for a in activities:
            r = a.get("responsible") or "Sin asignar"
            resp_map.setdefault(r, []).append(a["id"])
        
        for i, (resp, aids) in enumerate(resp_map.items(), 1):
            lid = _id("Lane", i)
            lane_ids[resp] = lid
            out.append(f'      <lane id="{lid}" name="{_esc(resp)}">')
            for aid in aids:
                out.append(f'        <flowNodeRef>{aid}</flowNodeRef>')
            out.append('      </lane>')
        
        out.append('    </laneSet>')
    
    # Events
    start_id, end_id = "StartEvent_1", "EndEvent_1"
    out.append(f'    <startEvent id="{start_id}" name="Inicio"/>')
    out.append(f'    <endEvent id="{end_id}" name="Fin"/>')
    
    # Tasks
    for a in activities:
        tid = a["id"]
        ttype = a.get("type")
        if not ttype:
            ttype = "serviceTask" if a.get("automated") else "userTask"
        
        out.append(f'    <{ttype} id="{tid}" name="{_esc(a["label"])}">')
        
        if show_times:
            time_info = []
            if a.get("time_standard"):
                time_info.append(f"⏱ Estándar: {a['time_standard']:.1f} min")
            if a.get("time_avg"):
                time_info.append(f"📊 Promedio: {a['time_avg']:.1f} min")
            
            if time_info:
                out.append(f'      <documentation>{_esc(" | ".join(time_info))}</documentation>')
        
        out.append(f'    </{ttype}>')
    
    # Gateways
    for i, g in enumerate(decisions, 1):
        gid = g.get("id") or _id("Gateway", i)
        name = g.get("name") or "Decisión"
        out.append(f'    <exclusiveGateway id="{gid}" name="{_esc(name)}"/>')
    
    # Boundary Timers
    for i, t in enumerate(timers, 1):
        on = t.get("on")
        if on not in act_by_id:
            continue
        bid = t.get("id") or _id("BoundaryTimer", i)
        cancel = str(t.get("cancelActivity", True)).lower()
        out.append(f'    <boundaryEvent id="{bid}" attachedToRef="{on}" cancelActivity="{cancel}">')
        out.append('      <timerEventDefinition/>')
        out.append('    </boundaryEvent>')
    
    # Messages
    for i, m in enumerate(messages, 1):
        direction = (m.get("direction") or "throw").lower()
        eid = m.get("id") or _id("MsgEvt", i)
        name = m.get("name") or "Mensaje"
        tag = "intermediateThrowEvent" if direction == "throw" else "intermediateCatchEvent"
        out.append(f'    <{tag} id="{eid}" name="{_esc(name)}">')
        out.append('      <messageEventDefinition/>')
        out.append(f'    </{tag}>')
    
    # ==========================================================================
    # SEQUENCE FLOWS
    # ==========================================================================
    
    flow_i = 1
    flow_list = []
    
    def _add_flow(src: str, dst: str, label: Optional[str] = None):
        nonlocal flow_i
        fid = _id("Flow", flow_i)
        flow_i += 1
        
        if label:
            out.append(f'    <sequenceFlow id="{fid}" sourceRef="{src}" targetRef="{dst}" name="{_esc(label)}"/>')
        else:
            out.append(f'    <sequenceFlow id="{fid}" sourceRef="{src}" targetRef="{dst}"/>')
        
        flow_list.append({"id": fid, "source": src, "target": dst})
    
    # Flujo automático
    if not flows and activities:
        _add_flow("StartEvent_1", activities[0]["id"])
        for i in range(len(activities) - 1):
            _add_flow(activities[i]["id"], activities[i + 1]["id"])
        _add_flow(activities[-1]["id"], "EndEvent_1")
    
    # Flujos explícitos
    for f in flows:
        _add_flow(f["source"], f["target"], f.get("name"))
    
    # Flujos de decisiones
    for g in decisions:
        incoming = g.get("incoming")
        gid = g.get("id") or "Gateway_undefined"
        if incoming:
            _add_flow(incoming, gid)
        for br in g.get("branches", []):
            _add_flow(gid, br["target"], br.get("name"))
    
    out.append("  </process>")
    
    # ==========================================================================
    # BPMN-DI
    # ==========================================================================
    
    if add_di:
        out.append('  <bpmndi:BPMNDiagram id="BPMNDiagram_1">')
        out.append('    <bpmndi:BPMNPlane id="BPMNPlane_1" bpmnElement="Collab_1">')
        
        # Pool
        total_lanes = max(1, len(layout.lane_map)) if use_lanes else 1
        pool_w = max([x + w for x, y, w, h in layout.positions.values()]) + 200
        pool_h = 120 + total_lanes * layout.DY
        
        out.append('      <bpmndi:BPMNShape id="Participant_1_di" bpmnElement="Participant_1" isHorizontal="true">')
        out.append(f'        <dc:Bounds x="50" y="50" width="{pool_w}" height="{pool_h}"/>')
        out.append('      </bpmndi:BPMNShape>')
        
        # Lanes
        if use_lanes:
            for resp, lane_idx in layout.lane_map.items():
                lid = lane_ids.get(resp, _id("Lane", lane_idx + 1))
                lane_y = 80 + lane_idx * layout.DY
                
                out.append(f'      <bpmndi:BPMNShape id="{lid}_di" bpmnElement="{lid}" isHorizontal="true">')
                out.append(f'        <dc:Bounds x="80" y="{lane_y}" width="{pool_w - 60}" height="{layout.DY - 50}"/>')
                out.append('      </bpmndi:BPMNShape>')
        
        # Shapes
        for elem_id, (x, y, w, h) in layout.positions.items():
            out.append(f'      <bpmndi:BPMNShape id="{elem_id}_di" bpmnElement="{elem_id}">')
            out.append(f'        <dc:Bounds x="{x}" y="{y}" width="{w}" height="{h}"/>')
            out.append('      </bpmndi:BPMNShape>')
        
        # Edges con waypoints optimizados
        for flow in flow_list:
            out.append(f'      <bpmndi:BPMNEdge id="{flow["id"]}_di" bpmnElement="{flow["id"]}">')
            
            waypoints = layout.get_waypoints(flow["source"], flow["target"])
            for wx, wy in waypoints:
                out.append(f'        <di:waypoint x="{wx}" y="{wy}"/>')
            
            out.append('      </bpmndi:BPMNEdge>')
        
        out.append('    </bpmndi:BPMNPlane>')
        out.append('  </bpmndi:BPMNDiagram>')
    
    out.append('</definitions>')
    return "\n".join(out)


# =============================================================================
# RENDERER
# =============================================================================

def render_bpmn_xml(xml_str: str, height: int = 800, key: str = "bpmn_viewer"):
    """Renderizar diagrama BPMN usando bpmn-js"""
    safe_xml = _jdumps(xml_str)
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            #{key}_canvas {{
                height: {height}px;
                border: 2px solid #1ABC9C;
                border-radius: 12px;
                background: #FAFAFA;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            .error {{
                color: #E74C3C;
                padding: 20px;
                font-family: Arial, sans-serif;
            }}
        </style>
    </head>
    <body>
        <div id="{key}_canvas"></div>
        <script src="https://unpkg.com/bpmn-js@11.5.0/dist/bpmn-viewer.development.js"></script>
        <script>
            (function() {{
                const xml = {safe_xml};
                const viewer = new BpmnJS({{ container: '#{key}_canvas' }});
                
                viewer.importXML(xml)
                    .then(() => {{
                        const canvas = viewer.get('canvas');
                        canvas.zoom('fit-viewport', 'auto');
                    }})
                    .catch(err => {{
                        document.getElementById('{key}_canvas').innerHTML = 
                            '<div class="error">❌ Error: ' + (err?.message || err) + '</div>';
                    }});
            }})();
        </script>
    </body>
    </html>
    """
    
    components.html(html, height=height + 20, scrolling=True)


# =============================================================================
# CONVERTER
# =============================================================================

def to_builder_inputs_from_process_data(process_data: Dict[str, Any]) -> Dict[str, Any]:
    """Convertir datos de proceso a formato builder"""
    acts_in = []
    
    for a in process_data.get("activities", []):
        acts_in.append({
            "id": a.get("id"),
            "name": a.get("compact_name") or a.get("name") or a.get("id"),
            "responsible": a.get("responsible") or "Sin asignar",
            "automated": bool(a.get("automated")),
            "time_standard": a.get("time_standard"),
            "time_avg": a.get("time_avg"),
            "time_min": a.get("time_min"),
            "time_max": a.get("time_max"),
        })
    
    flows_in = []
    if len(acts_in) >= 2:
        for i in range(len(acts_in) - 1):
            flows_in.append({
                "source": acts_in[i]["id"],
                "target": acts_in[i + 1]["id"]
            })
    
    return {
        "activities": acts_in,
        "flows": flows_in,
        "decisions": [],
        "timers": [],
        "messages": [],
        "subprocesses": [],
    }