import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import math
from simulation import run_simulation
from physics import calculate
from materials import CATALOG,SOURCES
from visualization import tensile_scene, elongation_view
st.set_page_config(page_title='YoungLab | Laboratorio virtual',page_icon='⚙️',layout='wide')
st.markdown('''<style>.block-container{max-width:1450px;padding-top:5rem} [data-testid="stMetric"]{background:#17283e;padding:16px;border-radius:12px;border:1px solid #28445d} h1,h2,h3{color:#65e0df} </style>''',unsafe_allow_html=True)
st.title('YoungLab | Laboratorio virtual de materiales')
st.write('Comparación computacional del módulo de Young en materiales de ingeniería')
st.caption('Modelo elástico lineal')
if 'custom' not in st.session_state: st.session_state.custom={}
if 'selection' not in st.session_state: st.session_state.selection=list(CATALOG)[:2]
if 'applied' not in st.session_state: st.session_state.applied=(list(CATALOG)[:2],5000.,100.,1000.)
if 'revision' not in st.session_state: st.session_state.revision=0

def footer():
    st.divider()
    st.caption('Autora: Angelica Samanta Castillo Guerra · YoungLab')

def left_table(frame):
    # Format numerics before rendering so both text and numbers align left.
    formatted=frame.copy()
    for col in formatted.select_dtypes(include='number').columns:
        formatted[col]=formatted[col].map(lambda x: f'{x:.9g}')
    html=formatted.to_html(index=False,escape=True,classes='younglab-table',border=0,justify='left')
    st.markdown('<div style="overflow-x:auto">'+html+'</div>',unsafe_allow_html=True)

st.markdown('''<style>.younglab-table{width:100%;border-collapse:collapse;margin-bottom:1rem}.younglab-table th,.younglab-table td{text-align:left!important;vertical-align:middle;padding:12px 14px;border:1px solid #2a394c}.younglab-table th{background:#17283e;color:#cbd5e1}.younglab-table td{background:#101b2c;color:#e2e8f0}</style>''',unsafe_allow_html=True)
with st.expander('＋ Registrar material personalizado'):
    with st.form('new'):
        c1,c2=st.columns(2); name=c1.text_input('Nombre'); modulus=c2.number_input('Módulo de Young (GPa)',min_value=0.000001,value=70.,format='%.6f'); source=st.text_input('Fuente del valor (opcional)')
        if st.form_submit_button('Agregar y seleccionar'):
            name=name.strip()
            if not name or name.casefold() in [m.casefold() for m in {**CATALOG,**st.session_state.custom}]: st.error('Usa un nombre nuevo y único.')
            else:
                st.session_state.custom[name]=('Personalizados',modulus,source.strip() or 'Dato del usuario sin verificar'); st.session_state.selection.append(name); st.success('Material agregado y seleccionado.')
catalog={**CATALOG,**st.session_state.custom}
colors=px.colors.qualitative.Safe
color_map={m:colors[i%len(colors)] for i,m in enumerate(catalog)}
st.header('01 / Configurar ensayo')
with st.container(border=True):
    c1,c2,c3=st.columns(3)
    if c1.button('Materiales del informe',use_container_width=True): st.session_state.selection=list(CATALOG)[:2]
    if c2.button('Seleccionar todos',use_container_width=True): st.session_state.selection=list(catalog)
    if c3.button('Limpiar selección',use_container_width=True): st.session_state.selection=[]
    selected=st.multiselect('Materiales a comparar (escribe para buscar)',list(catalog),key='selection',format_func=lambda m:f'{m} | {catalog[m][0]} | {catalog[m][1]:g} GPa')
    st.caption('Esta selección controla todas las gráficas, tablas y simulaciones. El catálogo completo está en Modelo y fuentes.')
    a,b,c=st.columns(3)
    a.number_input('Fuerza axial (N)',min_value=0.,value=5000.,step=100.,key='force')
    a.caption('Valor inicial sugerido: 5000 N')
    b.number_input('Área transversal (mm²)',min_value=0.001,value=100.,format='%.3f',key='area_draft')
    c.number_input('Longitud inicial (mm)',min_value=0.001,value=1000.,format='%.3f',key='length_draft')
    def apply_changes():
        st.session_state.applied=(list(st.session_state.selection),st.session_state.force,st.session_state.area_draft,st.session_state.length_draft)
        st.session_state.revision+=1
    def set_load(value):
        st.session_state.force=value
        # Load controls also execute the current draft settings.
        apply_changes()
    def unload(): set_load(0.)
    def load(): set_load(5000.)
    d,e=st.columns(2)
    d.button('Retirar carga (0 N)',on_click=unload,use_container_width=True)
    e.button('Restaurar carga (5000 N)',on_click=load,use_container_width=True)
    draft=(list(selected),st.session_state.force,st.session_state.area_draft,st.session_state.length_draft)
    clicked=st.button('Aplicar cambios',type='primary',on_click=apply_changes,use_container_width=True,disabled=not selected)
    if clicked: st.success('Simulación actualizada correctamente.')
    if draft!=st.session_state.applied: st.info('Hay cambios pendientes. Presiona Aplicar cambios para actualizar todos los resultados.')
    st.caption('Los cálculos internos se realizan en el Sistema Internacional.')
selected,F,area,length=st.session_state.applied
if not selected:
    st.info('Selecciona al menos un material y aplica los cambios.'); footer(); st.stop()
st.caption(f'Ensayo aplicado #{st.session_state.revision} · F = {F:g} N · A = {area:g} mm² · L₀ = {length:g} mm · {len(selected)} materiales')
A=area*1e-6; L=length/1000
params=dict(F=F,A=A,L0=L,materials={m:catalog[m][1]*1e9 for m in selected})
df=pd.DataFrame(run_simulation(params)).sort_values('E',ascending=False).reset_index(drop=True)
d=df.assign(E_GPa=df.E/1e9,sigma_MPa=df.sigma/1e6,elongacion_mm=df.delta_L*1000,longitud_final_mm=(df.L0+df.delta_L)*1000)
source_for=lambda m:SOURCES.get(catalog[m][2],catalog[m][2])
st.header('02 / Resultados del ensayo')
a,b,c,e=st.columns(4); a.metric('Materiales',len(df)); b.metric('Esfuerzo común',f'{F/A/1e6:.4g} MPa'); c.metric('Mayor módulo E',f'{d.E_GPa.max():g} GPa'); e.metric('Menor elongación',f'{d.elongacion_mm.min():.6g} mm')
st.caption('Mayor rigidez: '+', '.join(d.loc[d.E_GPa==d.E_GPa.max(),'material']))
st.caption('Nota: Simulación basada en un modelo elástico lineal idealizado. Use los valores para comparación académica de materiales.')
t0,t1,t2,t3,t4,t5=st.tabs(['Ensayo 3D','Comparación','Sensibilidad','Validación','Exportar','Modelo y fuentes'])
with t0:
    st.subheader('Banco virtual de tracción: ¿qué material se alarga más?')
    st.write('Todas las barras tienen la misma longitud inicial y área transversal. La mordaza izquierda permanece fija; la derecha se desplaza al aplicar la fuerza. Un módulo E mayor produce un alargamiento menor.')
    q1,q2,q3=st.columns(3)
    q1.metric('Carga actual',f'{F:g} N'); q2.metric('Longitud inicial común',f'{length:g} mm'); q3.metric('Área común',f'{area:g} mm²')
    u,v=st.columns(2)
    u.button('Retirar carga y observar recuperación',key='unload3d',on_click=unload,use_container_width=True)
    v.button('Aplicar 5000 N',key='load3d',on_click=load,use_container_width=True)
    visible=st.multiselect('Materiales visibles en el banco (solo afecta esta vista)',selected,default=selected[:min(4,len(selected))],key='visible_'+str(tuple(selected)))
    mode=st.radio('Escala de visualización',['Automática (recomendada)','Real (×1)'],horizontal=True)
    if visible:
        subset=df[df.material.isin(visible)].copy()
        maxstrain=subset.epsilon.max()
        if mode=='Automática (recomendada)':
            reference_strain=5000/(A*subset.E.min())
            effective=min(1e6,max(1,.40/reference_strain))
        else:
            effective=1
        if mode!='Real (×1)' and maxstrain*effective>1:
            effective=1/maxstrain
        st.caption(f'Escala longitudinal de desplazamiento ×{effective:.4g}. El mismo factor se aplica a todas las barras. La geometría transversal es esquemática; los resultados numéricos no se amplifican.')
        st.markdown('**Guía visual:** gris = mordazas · línea blanca discontinua = extremo original · amarillo = alargamiento visual y dirección de la fuerza.')
        view=st.radio('Vista del ensayo',['Frontal comparativa','Banco 3D'],horizontal=True)
        if view=='Banco 3D':
            st.plotly_chart(tensile_scene(subset,effective),use_container_width=True)
            st.caption('Puedes rotar la escena con el ratón. La vista inicial es casi frontal para facilitar la comparación.')
        else: st.plotly_chart(elongation_view(subset,effective),use_container_width=True)
        if F==0: st.success('Sin fuerza, las barras recuperan su longitud inicial dentro del modelo elástico ideal.')
        elif len(subset)>1:
            low=subset.loc[subset.delta_L.idxmin()]; high=subset.loc[subset.delta_L.idxmax()]
            if math.isclose(low.delta_L,high.delta_L,rel_tol=1e-12): st.info('Los materiales visibles presentan la misma elongación bajo estas condiciones.')
            else: st.info(f'{high.material} se alarga {high.delta_L/low.delta_L:.3g} veces lo que se alarga {low.material}. La diferencia se debe al módulo de Young, porque F, A y L₀ son iguales.')
        left_table(d[d.material.isin(visible)][['material','E_GPa','elongacion_mm','longitud_final_mm']].rename(columns={'material':'Material','E_GPa':'E (GPa)','elongacion_mm':'Elongación real (mm)','longitud_final_mm':'Longitud final real (mm)'}))
    else: st.info('Selecciona al menos una probeta para visualizar el ensayo.')
with t1:
    st.subheader('Curvas esfuerzo–deformación')
    fig=go.Figure()
    for r in d.itertuples(): fig.add_scatter(x=[0,r.epsilon],y=[0,r.sigma_MPa],mode='lines+markers',name=r.material,line=dict(color=color_map[r.material],width=3))
    fig.update_layout(xaxis_title='Deformación unitaria ε',yaxis_title='Esfuerzo σ (MPa)',legend=dict(orientation='h',y=-.2),height=450)
    st.plotly_chart(fig,use_container_width=True)
    labels={'material':'Material','E_GPa':'Módulo E (GPa)','sigma_MPa':'Esfuerzo (MPa)','epsilon':'Deformación ε','elongacion_mm':'Elongación (mm)','longitud_final_mm':'Longitud final (mm)'}
    table=d[list(labels)].rename(columns=labels)
    left_table(table)
    c1,c2=st.columns(2)
    c1.plotly_chart(px.bar(d,x='E_GPa',y='material',orientation='h',color='material',color_discrete_map=color_map,title='Ranking de rigidez',labels=labels).update_layout(showlegend=False,yaxis={'autorange':'reversed'}),use_container_width=True)
    c2.plotly_chart(px.bar(d,x='material',y='elongacion_mm',color='material',color_discrete_map=color_map,title='Elongación comparada',labels=labels).update_layout(showlegend=False),use_container_width=True)
    if F>0 and len(d)>1: st.info(f'La menor elongación es {100*(1-d.elongacion_mm.min()/d.elongacion_mm.max()):.2f} % inferior a la mayor, bajo las mismas condiciones.')
    if F==0: st.info('Sin carga, todos los materiales tienen elongación cero en el modelo ideal.')
with t2:
    st.subheader('¿Qué ocurre si cambiamos una variable?')
    var=st.selectbox('Variable a modificar',['F','A','L0'],format_func=lambda x:{'F':'Fuerza axial','A':'Área transversal','L0':'Longitud inicial'}[x])
    factor=st.slider('Intervalo respecto al valor base (%)',10,300,(50,200),step=10)
    base=params[var] or 5000.; rows=[]
    if params[var]==0: st.caption('Se usa una fuerza base de 5000 N para el barrido, ya que la carga actual es cero.')
    for i in range(31):
        p=dict(params); p[var]=base*(factor[0]+(factor[1]-factor[0])*i/30)/100; rows.extend(run_simulation(p))
    sweep=pd.DataFrame(rows); sweep['Elongación (mm)']=sweep.delta_L*1000; sweep['Esfuerzo (MPa)']=sweep.sigma/1e6; sweep['Deformación ε']=sweep.epsilon
    y=st.selectbox('Resultado a observar',['Elongación (mm)','Esfuerzo (MPa)','Deformación ε'])
    st.plotly_chart(px.line(sweep,x=var,y=y,color='material',color_discrete_map=color_map,labels={'F':'Fuerza (N)','A':'Área (m²)','L0':'Longitud (m)','material':'Material'}),use_container_width=True)
    st.info({'F':'Al aumentar F, aumentan σ, ε y ΔL.','A':'Al aumentar A, disminuyen σ, ε y ΔL.','L0':'Al aumentar L₀, aumenta ΔL; σ y ε no cambian.'}[var])
    st.download_button('Descargar análisis de sensibilidad',sweep.to_csv(index=False).encode('utf-8-sig'),'sensibilidad.csv','text/csv')
with t3:
    st.subheader('Verificación analítica del código')
    r=calculate(5000,0.0001,1,70e9); expected={'sigma':50000000.,'epsilon':0.0007142857142857143,'delta_L':0.0007142857142857143}
    st.caption('Caso patrón del informe: F = 5000 N, A = 0.0001 m², L₀ = 1 m, E = 70 GPa.')
    st.table(pd.DataFrame([{'Magnitud':{'sigma':'Esfuerzo (Pa)','epsilon':'Deformación ε','delta_L':'Elongación (m)'}[k],'Analítico':f'{v:.9g}','Simulador':f'{r[k]:.9g}','Diferencia (%)':f'{abs(r[k]-v)/v*100:.3e}'} for k,v in expected.items()]))
    st.subheader('Contraste independiente (opcional)')
    st.caption('Esta selección solo sirve para validar; no cambia los materiales del ensayo. Introduce datos medidos en la región lineal y su fuente.')
    m=st.selectbox('Material a validar',selected)
    with st.form('validation'):
        c1,c2=st.columns(2); stress=c1.number_input('Esfuerzo medido (MPa)',min_value=0.,value=0.,format='%.6f'); strain=c2.number_input('Deformación unitaria (ej. 0.0001)',min_value=0.,value=0.,format='%.9f'); source=st.text_input('Referencia independiente (DOI, artículo o ensayo)'); submit=st.form_submit_button('Calcular diferencia')
    if submit:
        if not (stress>0 and 0<strain<1 and source.strip()): st.error('Ingresa esfuerzo positivo, deformación decimal entre 0 y 1 y una fuente independiente.')
        else:
            if strain>.01: st.warning('Comprueba que este dato pertenezca a la región lineal.')
            E=stress/1000/strain; ref=catalog[m][1]; c1,c2,c3=st.columns(3); c1.metric('E calculado',f'{E:.6g} GPa'); c2.metric('E de referencia',f'{ref:g} GPa'); c3.metric('Diferencia',f'{abs(E-ref)/ref*100:.4g} %'); st.caption('Fuente declarada: '+source)
    st.caption('La coincidencia analítica verifica las ecuaciones, pero no constituye validación experimental.')
with t4:
    st.subheader('Descargar resultados de la investigación')
    export=d.assign(categoria=d.material.map(lambda m:catalog[m][0]),fuente=d.material.map(source_for))
    st.download_button('Resultados completos CSV (SI + unidades prácticas)',export.to_csv(index=False).encode('utf-8-sig'),'younglab_resultados.csv','text/csv')
    summary=f'YoungLab\nF = {F:g} N; A = {A:g} m²; L0 = {L:g} m\nModelo lineal idealizado para comparación académica de materiales.\n'+ '\n'.join(f'{r.material}: E={r.E_GPa:g} GPa; ε={r.epsilon:.8g}; ΔL={r.elongacion_mm:.8g} mm; fuente={source_for(r.material)}' for r in d.itertuples())
    st.download_button('Resumen del ensayo TXT',summary.encode('utf-8'),'younglab_resumen.txt','text/plain'); st.code(summary,language=None)
with t5:
    st.latex(r'\sigma=F/A\quad\varepsilon=\sigma/E\quad\Delta L=FL_0/(AE)')
    st.write('Barra de sección constante, carga axial estática, pequeñas deformaciones, módulo constante. Los compuestos se representan mediante un módulo efectivo en la dirección de carga.')
    categories=st.multiselect('Filtrar catálogo por categoría',list(dict.fromkeys(v[0] for v in catalog.values())),default=list(dict.fromkeys(v[0] for v in catalog.values())))
    st.dataframe(pd.DataFrame([{'Material':m,'Categoría':v[0],'E (GPa)':v[1],'Fuente':source_for(m)} for m,v in catalog.items() if v[0] in categories]),hide_index=True,use_container_width=True)
    st.markdown('Referencias del informe: [Tripathi et al.](https://doi.org/10.1007/978-981-97-1306-6_42) y [Zeleke et al.](https://doi.org/10.1155/amse/5552564).')
    st.caption('Los valores del catálogo son nominales y las fuentes se conservan de V5; no se han cotejado aquí con publicaciones originales. Los personalizados duran durante la sesión.')

footer()
