import math
import plotly.graph_objects as go

PALETTE=['#55c8e9','#b79bf8','#f7ba68','#4ade80','#fb7185','#818cf8','#facc15','#2dd4bf','#f472b6','#94a3b8']

def tensile_scene(df, amplification):
    fig=go.Figure()
    def block(x0,x1,y0,y1,z0,z1,color):
        fig.add_trace(go.Mesh3d(x=[x0,x1,x1,x0,x0,x1,x1,x0],y=[y0,y0,y1,y1,y0,y0,y1,y1],z=[z0,z0,z0,z0,z1,z1,z1,z1],i=[0,0,4,4,0,0,1,1,2,2,3,3],j=[1,2,5,6,1,5,2,6,3,7,0,4],k=[2,3,6,7,5,4,6,5,7,6,4,7],color=color,showlegend=False,hoverinfo='skip',flatshading=True))
    def line(x,y,z,color,dash='solid',width=4):
        fig.add_trace(go.Scatter3d(x=x,y=y,z=z,mode='lines',line=dict(color=color,dash=dash,width=width),showlegend=False,hoverinfo='skip'))
    def label(x,y,z,text,color='#e2e8f0'):
        fig.add_trace(go.Scatter3d(x=[x],y=[y],z=[z],mode='text',text=[text],textfont=dict(color=color,size=12),showlegend=False,hoverinfo='skip'))
    maxend=max(1.45,1+df.epsilon.max()*amplification)
    for idx,r in enumerate(df.itertuples()):
        y=-idx*.85; end=1+r.epsilon*amplification; color=PALETTE[idx%len(PALETTE)]
        block(-.12,0,y-.16,y+.16,-.16,.16,'#64748b')
        block(end,end+.12,y-.16,y+.16,-.16,.16,'#64748b')
        n=32; radius=.075; xs=[]; ys=[]; zs=[]
        for x in [0,end]:
            for j in range(n):
                t=2*math.pi*j/n; xs.append(x); ys.append(y+radius*math.cos(t)); zs.append(radius*math.sin(t))
        ii=[]; jj=[]; kk=[]
        for j in range(n):
            q=(j+1)%n; ii.extend([j,j]); jj.extend([q,q+n]); kk.extend([q+n,j+n])
        fig.add_trace(go.Mesh3d(x=xs,y=ys,z=zs,i=ii,j=jj,k=kk,color=color,showlegend=False,hovertemplate=f'{r.material}<br>ΔL real = {r.delta_L*1000:.6g} mm<extra></extra>'))
        # Initial endpoint and common reference dimension.
        line([1,1],[y-.31,y+.31],[.20,.20],'#f8fafc','dash',5)
        line([0,1],[y+.23,y+.23],[.20,.20],'#94a3b8')
        line([0,0],[y+.17,y+.29],[.20,.20],'#94a3b8')
        label(.5,y+.28,.23,'L₀ inicial')
        if end>1:
            line([1,end],[y-.22,y-.22],[.20,.20],'#fbbf24',width=8)
            line([end,end],[y-.29,y-.15],[.20,.20],'#fbbf24')
            line([end+.13,end+.36],[y,y],[0,0],'#fbbf24',width=7)
            fig.add_trace(go.Cone(x=[end+.36],y=[y],z=[0],u=[1],v=[0],w=[0],sizemode='absolute',sizeref=.10,anchor='tip',colorscale=[[0,'#fbbf24'],[1,'#fbbf24']],showscale=False,hoverinfo='skip'))
            label(end+.26,y,.16,'F','#fbbf24')
        label(.48,y-.34,.26,f'{r.material} | ΔL = {r.delta_L*1000:.5g} mm',color)
    fig.update_layout(template='plotly_dark',height=max(450,170*len(df)),margin=dict(l=0,r=0,t=10,b=0),scene=dict(xaxis=dict(visible=False,range=[-.25,maxend+.48]),yaxis=dict(visible=False,range=[-(len(df)-1)*.85-.5,.5]),zaxis=dict(visible=False,range=[-.3,.4]),aspectmode='manual',aspectratio=dict(x=2.8,y=max(.85,len(df)*.95),z=.35),camera=dict(eye=dict(x=.18,y=-.38,z=2.2),up=dict(x=0,y=1,z=0),projection=dict(type='orthographic'))))
    return fig

def elongation_view(df, amplification):
    """Shared scale, explicit initial endpoint, magnified displacement only."""
    fig=go.Figure(); maxend=max(1.45,1+df.epsilon.max()*amplification)
    for i,r in enumerate(df.itertuples()):
        y=-i; end=1+r.epsilon*amplification; color=PALETTE[i%len(PALETTE)]
        fig.add_shape(type='rect',x0=0,x1=1,y0=y-.19,y1=y+.19,fillcolor=color,opacity=.7,line=dict(width=0))
        if end>1: fig.add_shape(type='rect',x0=1,x1=end,y0=y-.19,y1=y+.19,fillcolor='#fbbf24',line=dict(width=0))
        fig.add_shape(type='rect',x0=-.045,x1=0,y0=y-.29,y1=y+.29,fillcolor='#64748b',line=dict(width=0))
        fig.add_shape(type='rect',x0=end,x1=end+.045,y0=y-.29,y1=y+.29,fillcolor='#64748b',line=dict(width=0))
        if r.F>0: fig.add_annotation(x=end+.17,y=y,ax=end+.055,ay=y,axref='x',ayref='y',text='F',showarrow=True,arrowhead=3,arrowcolor='#fbbf24',font=dict(color='#fbbf24'))
        fig.add_annotation(x=0,y=y+.36,xanchor='left',text=f'{r.material} · ΔL real = {r.delta_L*1000:.6g} mm',showarrow=False,font=dict(color=color,size=13))
    fig.add_vline(x=1,line_dash='dash',line_color='white',annotation_text='Extremo inicial',annotation_position='top left')
    fig.update_layout(template='plotly_dark',height=max(260,105*len(df)+100),margin=dict(l=15,r=15,t=50,b=50),xaxis=dict(range=[-.1,maxend+.24],title='Posición visual normalizada (L₀ = 1)',fixedrange=True),yaxis=dict(range=[-len(df)+.4,.7],visible=False,fixedrange=True),showlegend=False)
    return fig
