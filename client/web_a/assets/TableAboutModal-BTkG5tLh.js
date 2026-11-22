const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["./diamond-Cu6DYs_T.js","./teact-DAySa78n.js","./core-wqAUrhUS.js","./rolldown-runtime-hePW80VL.js","./useBackgroundMode-UVveOKAB.js","./math-BFWfKrQs.js","./animation-CysWSywp.js","./FullNameTitle-CJCx7az-.js","./InputText-CwYKnwM9.js","./colors-CnW9e24q.js","./buffer-CJ4aTzVB.js","./base64-NShRejUv.js","./preload-helper-CRzLMJPS.js","./usePriorityPlaybackCheck-CD7hijnm.js","./InputText-CmlujDKi.css","./Transition-DF_ftBK5.js","./gpuCanvas-cfCPXdIf.js","./device-DtUaxcTW.js","./Transition-Cj4B4ITA.css","./FullNameTitle-DJnmq8Dr.css","./WalletAppIcon-BColnzsx.js","./PasswordForm-BDRgo-Zn.js","./Modal-B4enXKcN.js","./index-CL3OkT6N.js","./useMultiaccountInfo-BIL6v3RC.js","./captureEscKeyListener-DTF2ECf5.js","./registry-BxCzW8qd.js","./cycleRestrict-Bb2qNUJe.js","./messageSummary-DvtNzpda.js","./Checkbox-OoBmAz_A.js","./codeLanguages-CQGpvknJ.js","./useModuleLoader-B2M9YZTz.js","./Checkbox-BHMhHuvQ.css","./index-BDwqW33i.css","./Modal-O-QVlnfS.css","./WalletAppIcon-DOlZ15vj.css","./model-X_FhpqS2.js","./gpu-BYqerEqr.js"])))=>i.map(i=>d[i]);
import{Dh as e,Eh as t,G as n,I as r,Kn as i,Xt as a,Zt as o,km as s,m as c,n as l,p as u,r as d,yh as f}from"./InputText-CwYKnwM9.js";import{C as p,N as m,b as h,f as g,j as _,pr as v,v as y,x as b}from"./teact-DAySa78n.js";import{E as x,ht as S}from"./colors-CnW9e24q.js";import{i as C,t as w}from"./useBackgroundMode-UVveOKAB.js";import{t as T}from"./preload-helper-CRzLMJPS.js";import{St as ee,V as E,d as te}from"./Transition-DF_ftBK5.js";import{l as ne}from"./FullNameTitle-CJCx7az-.js";import{t as D}from"./ListItem-Rc8m_2pG.js";import{v as O}from"./Modal-B4enXKcN.js";import{w as re}from"./WalletAppIcon-BColnzsx.js";var k=`/home/torabek/telegram-tt/src/components/ui/TextArea.tsx`,A=g(({ref:t,id:r,className:i,value:a,label:o,error:c,success:u,disabled:d,readOnly:f,placeholder:h,autoComplete:g,inputMode:x,maxLength:S,maxLengthIndicator:w,hasLengthIndicator:T,tabIndex:ee,onChange:E,onInput:te,onKeyPress:ne,onKeyDown:D,onBlur:O,onPaste:re,noReplaceNewlines:A})=>{let j=p();t&&(j=t);let M=n(),N=c||u||o,P=s(`input-group`,a&&`touched`,c?`error`:u&&`success`,d&&`disabled`,f&&`disabled`,N&&`with-label`,i),F=p(),I=C(e=>{F.current=e.value,m(()=>{e.style.height=`0`,_(()=>{let t=e.scrollHeight;return()=>{e.style.height=`${t}px`}})})});b(()=>{let e=j.current;e&&e.value!==F.current&&I(e)},[a]);let L=y(e=>{let t=e.currentTarget;if(!A){let e=t.selectionEnd;t.value=t.value.replace(/\n/g,` `),t.selectionEnd=e}I(t),E?.(e)},[A,E]);return e(`div`,{className:P,dir:M.isRtl?`rtl`:void 0,children:[e(`textarea`,{ref:j,className:`form-control`,id:r,dir:`auto`,value:a||``,tabIndex:ee,placeholder:h,maxLength:S,autoComplete:g,spellCheck:!v&&void 0,inputMode:x,disabled:d,readOnly:f,onChange:L,onInput:te,onKeyPress:ne,onKeyDown:D,onBlur:O,onPaste:re,"aria-label":N},void 0,!1,{fileName:k,lineNumber:122,columnNumber:7},void 0),N&&e(`label`,{htmlFor:r,children:N},void 0,!1,{fileName:k,lineNumber:145,columnNumber:9},void 0),(w||T&&S!==void 0)&&e(`div`,{className:`max-length-indicator`,children:e(l,{text:w||Math.max(0,S-(a||``).length).toString()},void 0,!1,{fileName:k,lineNumber:149,columnNumber:11},void 0)},void 0,!1,{fileName:k,lineNumber:148,columnNumber:9},void 0)]},void 0,!0,{fileName:k,lineNumber:121,columnNumber:5},void 0)}),j=x(`#0098EA`),M={blue:j,blueGradient:[x(`#0158AF`),x(`#67D0FF`)],purple:x(`#966FFE`),purpleGradient:[x(`#6B93FF`),x(`#E46ACE`)],gold:x(`#FFBF0A`),goldGradient:[x(`#FDEB32`),x(`#D75902`)]},N={particleCount:5,distanceLimit:1,fadeInTime:.05,minLifetime:3,maxLifetime:3,maxStartTimeDelay:0,selfDestroyTime:3,minSpawnRadius:5,maxSpawnRadius:50},P={width:350,height:230,particleCount:100,color:j,speed:18,baseSize:6,minSpawnRadius:35,maxSpawnRadius:70,distanceLimit:.7,fadeInTime:.25,fadeOutTime:1,minLifetime:4,maxLifetime:6,maxStartTimeDelay:3,edgeFadeZone:50,centerShift:[0,0],accelerationFactor:3,selfDestroyTime:0},F=.67,I=1.33,L=2.2,R=new Map;function ie(e,t){let n=R.get(e);return n||(n=ae(e),R.set(e,n)),n.addSystem(t)}function ae(e){let t=e.getContext(`webgl`,{alpha:!0,antialias:!1,preserveDrawingBuffer:!1});if(!t)throw Error(`WebGL not supported`);let n=z(t,t.VERTEX_SHADER,oe),r=z(t,t.FRAGMENT_SHADER,se);if(!n||!r)throw Error(`Failed to create shaders`);let i=ce(t,n,r);if(!i)throw Error(`Failed to create shader program`);let a=window.devicePixelRatio||1,o=new Map,s={attributes:{startPosition:t.getAttribLocation(i,`a_startPosition`),velocity:t.getAttribLocation(i,`a_velocity`),startTime:t.getAttribLocation(i,`a_startTime`),lifetime:t.getAttribLocation(i,`a_lifetime`),size:t.getAttribLocation(i,`a_size`),baseOpacity:t.getAttribLocation(i,`a_baseOpacity`),color:t.getAttribLocation(i,`a_color`)},uniforms:{resolution:t.getUniformLocation(i,`u_resolution`),time:t.getUniformLocation(i,`u_time`),canvasWidth:t.getUniformLocation(i,`u_canvasWidth`),canvasHeight:t.getUniformLocation(i,`u_canvasHeight`),accelerationFactor:t.getUniformLocation(i,`u_accelerationFactor`),fadeInTime:t.getUniformLocation(i,`u_fadeInTime`),fadeOutTime:t.getUniformLocation(i,`u_fadeOutTime`),edgeFadeZone:t.getUniformLocation(i,`u_edgeFadeZone`),rotationMatrices:t.getUniformLocation(i,`u_rotationMatrices`),spawnCenter:t.getUniformLocation(i,`u_spawnCenter`)}},c,l;function u(e){let n=new le(e.seed),{config:r}=e,i=new Float32Array(r.particleCount*2),o=new Float32Array(r.particleCount*2),s=new Float32Array(r.particleCount),c=new Float32Array(r.particleCount),l=new Float32Array(r.particleCount),u=new Float32Array(r.particleCount),d=new Float32Array(r.particleCount*3);for(let t=0;t<r.particleCount;t++){let f=n.next()*Math.PI*2,p=n.nextBetween(r.minSpawnRadius,r.maxSpawnRadius),m=Math.cos(f),h=Math.sin(f),g=e.centerX+m*p,_=e.centerY+h*p;i[t*2]=g*a,i[t*2+1]=_*a,c[t]=n.nextBetween(r.minLifetime,r.maxLifetime),s[t]=n.next()*r.maxStartTimeDelay;let v=n.nextBetween(e.avgDistance*r.distanceLimit*.5,e.avgDistance*r.distanceLimit)/c[t]*a;o[t*2]=m*v,o[t*2+1]=h*v;let y=n.next();y<.3?l[t]=r.baseSize*F*a:y<.7?l[t]=r.baseSize*I*a:l[t]=r.baseSize*L*a,u[t]=n.nextBetween(.3,.8);let[b,x,S]=de(r.color,n).coords;d[t*3]=b||0,d[t*3+1]=x||0,d[t*3+2]=S||0}t.bindBuffer(t.ARRAY_BUFFER,e.buffers.startPosition),t.bufferData(t.ARRAY_BUFFER,i,t.STATIC_DRAW),t.bindBuffer(t.ARRAY_BUFFER,e.buffers.velocity),t.bufferData(t.ARRAY_BUFFER,o,t.STATIC_DRAW),t.bindBuffer(t.ARRAY_BUFFER,e.buffers.startTime),t.bufferData(t.ARRAY_BUFFER,s,t.STATIC_DRAW),t.bindBuffer(t.ARRAY_BUFFER,e.buffers.lifetime),t.bufferData(t.ARRAY_BUFFER,c,t.STATIC_DRAW),t.bindBuffer(t.ARRAY_BUFFER,e.buffers.size),t.bufferData(t.ARRAY_BUFFER,l,t.STATIC_DRAW),t.bindBuffer(t.ARRAY_BUFFER,e.buffers.baseOpacity),t.bufferData(t.ARRAY_BUFFER,u,t.STATIC_DRAW),t.bindBuffer(t.ARRAY_BUFFER,e.buffers.color),t.bufferData(t.ARRAY_BUFFER,d,t.STATIC_DRAW)}function d(){let n=0,r=0;o.forEach(e=>{n=Math.max(n,e.config.width),r=Math.max(r,e.config.height)}),o.size===0&&(n=P.width,r=P.height),(e.width!==n*a||e.height!==r*a)&&(e.width=n*a,e.height=r*a,e.style.width=n+`px`,e.style.height=r+`px`),t.viewport(0,0,e.width,e.height)}function f(){t.useProgram(i),t.uniform2f(s.uniforms.resolution,e.width,e.height),t.uniformMatrix2fv(s.uniforms.rotationMatrices,!1,ue()),t.enable(t.BLEND),t.blendFunc(t.ONE,t.ONE_MINUS_SRC_ALPHA),t.clearColor(0,0,0,0)}function p(e){c&&=(t.clear(t.COLOR_BUFFER_BIT),o.forEach(n=>{let r=(e-n.startTime)/1e3;t.uniform1f(s.uniforms.time,r),t.uniform1f(s.uniforms.canvasWidth,n.config.width*a),t.uniform1f(s.uniforms.canvasHeight,n.config.height*a),t.uniform1f(s.uniforms.accelerationFactor,n.config.accelerationFactor),t.uniform1f(s.uniforms.fadeInTime,n.config.fadeInTime),t.uniform1f(s.uniforms.fadeOutTime,n.config.fadeOutTime),t.uniform1f(s.uniforms.edgeFadeZone,n.config.edgeFadeZone*a),t.uniform2f(s.uniforms.spawnCenter,n.centerX*a,n.centerY*a),t.bindBuffer(t.ARRAY_BUFFER,n.buffers.startPosition),t.enableVertexAttribArray(s.attributes.startPosition),t.vertexAttribPointer(s.attributes.startPosition,2,t.FLOAT,!1,0,0),t.bindBuffer(t.ARRAY_BUFFER,n.buffers.velocity),t.enableVertexAttribArray(s.attributes.velocity),t.vertexAttribPointer(s.attributes.velocity,2,t.FLOAT,!1,0,0),t.bindBuffer(t.ARRAY_BUFFER,n.buffers.startTime),t.enableVertexAttribArray(s.attributes.startTime),t.vertexAttribPointer(s.attributes.startTime,1,t.FLOAT,!1,0,0),t.bindBuffer(t.ARRAY_BUFFER,n.buffers.lifetime),t.enableVertexAttribArray(s.attributes.lifetime),t.vertexAttribPointer(s.attributes.lifetime,1,t.FLOAT,!1,0,0),t.bindBuffer(t.ARRAY_BUFFER,n.buffers.size),t.enableVertexAttribArray(s.attributes.size),t.vertexAttribPointer(s.attributes.size,1,t.FLOAT,!1,0,0),t.bindBuffer(t.ARRAY_BUFFER,n.buffers.baseOpacity),t.enableVertexAttribArray(s.attributes.baseOpacity),t.vertexAttribPointer(s.attributes.baseOpacity,1,t.FLOAT,!1,0,0),t.bindBuffer(t.ARRAY_BUFFER,n.buffers.color),t.enableVertexAttribArray(s.attributes.color),t.vertexAttribPointer(s.attributes.color,3,t.FLOAT,!1,0,0),t.drawArrays(t.POINTS,0,n.config.particleCount)}),requestAnimationFrame(p))}function m(e){let n=S(),r={...P,...e},i={id:n,config:r,buffers:{startPosition:t.createBuffer(),velocity:t.createBuffer(),startTime:t.createBuffer(),lifetime:t.createBuffer(),size:t.createBuffer(),baseOpacity:t.createBuffer(),color:t.createBuffer()},startTime:performance.now(),seed:Math.floor(Math.random()*1e6),centerX:r.width/2+r.centerShift[0],centerY:r.height/2+r.centerShift[1],avgDistance:(r.width/2+r.height/2)/2};return o.set(n,i),u(i),d(),r.selfDestroyTime&&(i.selfDestroyTimeout=window.setTimeout(()=>{h(n)},r.selfDestroyTime*1e3)),o.size===1&&(f(),l=w.subscribe(()=>{let e=!w();e&&!c?c=requestAnimationFrame(p):!e&&c&&(cancelAnimationFrame(c),c=void 0)}),c=requestAnimationFrame(p)),()=>h(n)}function h(e){let n=o.get(e);n&&(n.selfDestroyTimeout&&clearTimeout(n.selfDestroyTimeout),Object.values(n.buffers).forEach(e=>{e&&t.deleteBuffer(e)}),o.delete(e),o.size===0&&g())}function g(){c!==void 0&&(cancelAnimationFrame(c),c=void 0),l?.(),o.clear(),t.deleteProgram(i),t.deleteShader(n),t.deleteShader(r),R.delete(e)}return{addSystem:m}}var oe=`
    attribute vec2 a_startPosition;
    attribute vec2 a_velocity;
    attribute float a_startTime;
    attribute float a_lifetime;
    attribute float a_size;
    attribute float a_baseOpacity;
    attribute vec3 a_color;

    uniform vec2 u_resolution;
    uniform float u_time;
    uniform float u_canvasWidth;
    uniform float u_canvasHeight;
    uniform float u_accelerationFactor;
    uniform float u_fadeInTime;
    uniform float u_fadeOutTime;
    uniform float u_edgeFadeZone;
    uniform mat2 u_rotationMatrices[18];
    uniform vec2 u_spawnCenter;

    varying float v_opacity;
    varying vec3 v_color;

    void main() {
        float totalAge = u_time - a_startTime;
        float age = mod(totalAge, a_lifetime);

        // For the initial animation, fade in all particles
        float globalFadeIn = min(u_time / u_fadeInTime, 1.0);

        float lifeRatio = age / a_lifetime;

        // Calculate rotation based on completed lifecycles
        float lifecycleCount = floor(totalAge / a_lifetime);
        int rotationIndex = int(mod(lifecycleCount, 18.0));

        // Get rotation matrix
        mat2 rotationMatrix = u_rotationMatrices[rotationIndex];

        // Rotate start position around spawn center
        vec2 startOffset = a_startPosition - u_spawnCenter;
        vec2 rotatedStartOffset = rotationMatrix * startOffset;
        vec2 rotatedStartPosition = u_spawnCenter + rotatedStartOffset;

        // Apply rotation matrix to velocity
        vec2 rotatedVelocity = rotationMatrix * a_velocity;

        // Apply shoot-out effect: fast initial speed that slows down
        float speedMultiplier = 1.0 + u_accelerationFactor * exp(-3.0 * lifeRatio);

        vec2 position = rotatedStartPosition + rotatedVelocity * age * speedMultiplier;

        float opacity = 1.0;
        if (lifeRatio < u_fadeInTime / a_lifetime) {
            opacity = (lifeRatio * a_lifetime) / u_fadeInTime;
        } else if (lifeRatio > 1.0 - u_fadeOutTime / a_lifetime) {
            opacity = (1.0 - lifeRatio) * a_lifetime / u_fadeOutTime;
        }
        opacity *= a_baseOpacity * globalFadeIn;

        float distToLeft = position.x;
        float distToRight = u_canvasWidth - position.x;
        float distToTop = position.y;
        float distToBottom = u_canvasHeight - position.y;
        float distToEdge = min(min(distToLeft, distToRight), min(distToTop, distToBottom));

        if (distToEdge < u_edgeFadeZone) {
            opacity *= distToEdge / u_edgeFadeZone;
        }

        vec2 clipSpace = ((position / u_resolution) * 2.0 - 1.0) * vec2(1, -1);
        gl_Position = vec4(clipSpace, 0, 1);
        gl_PointSize = a_size;
        v_opacity = opacity;
        v_color = a_color;
    }
`,se=`
    precision mediump float;

    varying float v_opacity;
    varying vec3 v_color;

    void main() {
        vec2 coord = gl_PointCoord - vec2(0.5);

        // Create a four-pointed star
        float absX = abs(coord.x);
        float absY = abs(coord.y);

        // Star parameters
        float innerSize = 0.12;    // Size of center square
        float armLength = 0.45;    // Length of star arms
        float armWidth = 0.08;     // Half-width of star arms at base

        float dist = 1.0; // Default to outside

        // Center square
        if (absX <= innerSize && absY <= innerSize) {
            dist = max(absX, absY) - innerSize;
        }
        // Horizontal arms (left and right points)
        else if (absY <= armWidth && absX <= armLength) {
            // Taper the arms - they get narrower toward the tips
            float normalizedX = (absX - innerSize) / (armLength - innerSize);
            float taperFactor = 1.0 - normalizedX * 0.8; // Taper to 20% of original width
            float currentArmWidth = armWidth * taperFactor;
            dist = absY - currentArmWidth;
        }
        // Vertical arms (top and bottom points)
        else if (absX <= armWidth && absY <= armLength) {
            // Taper the arms - they get narrower toward the tips
            float normalizedY = (absY - innerSize) / (armLength - innerSize);
            float taperFactor = 1.0 - normalizedY * 0.8; // Taper to 20% of original width
            float currentArmWidth = armWidth * taperFactor;
            dist = absX - currentArmWidth;
        }

        // Use smoothstep for anti-aliasing to reduce subpixel artifacts
        float alpha = 1.0 - smoothstep(-0.01, 0.01, dist);

        if (alpha <= 0.0) {
            discard;
        }

        gl_FragColor = vec4(v_color * v_opacity * alpha, v_opacity * alpha);
    }
`;function z(e,t,n){let r=e.createShader(t);if(r){if(e.shaderSource(r,n),e.compileShader(r),!e.getShaderParameter(r,e.COMPILE_STATUS))e.deleteShader(r);else return r}}function ce(e,t,n){let r=e.createProgram();if(r){if(e.attachShader(r,t),e.attachShader(r,n),e.linkProgram(r),!e.getProgramParameter(r,e.LINK_STATUS))e.deleteProgram(r);else return r}}var le=class{seed;constructor(e){this.seed=e}next(){return this.seed=(this.seed*9301+49297)%233280,this.seed/233280}nextBetween(e,t){return e+(t-e)*this.next()}},B;function ue(){if(!B){B=new Float32Array(72);for(let e=0;e<18;e++){let t=220*Math.PI/180*e,n=Math.cos(t),r=Math.sin(t);B[e*4]=n,B[e*4+1]=r,B[e*4+2]=-r,B[e*4+3]=n}}return B}function de(e,t){if(`coords`in e)return e;let[n,r]=e,[i,a,o]=n.coords,[s,c,l]=r.coords;return x({space:`srgb`,coords:[t.nextBetween(i||0,s||0),t.nextBetween(a||0,c||0),t.nextBetween(o||0,l||0)]})}var fe={sparkles:`JxY8hVTW`},pe=`/home/torabek/telegram-tt/src/components/common/InteractiveSparkles.tsx`,me={centerShift:[0,-36]},he=15,ge=g(({color:t=`purple`,centerShift:n=me.centerShift,isDisabled:r,className:i,onRequestAnimation:a})=>{let o=p(),c=p(0);return b(()=>{if(!r)return ie(o.current,{color:M[`${t}Gradient`],centerShift:n})},[n,t,r]),h(()=>{a&&a(()=>{if(r)return;let e=Date.now();e-c.current<he||(c.current=e,ie(o.current,{color:M[`${t}Gradient`],centerShift:n,...N}))})},[n,t,r,a]),e(`canvas`,{ref:o,className:s(fe.sparkles,i)},void 0,!1,{fileName:pe,lineNumber:66,columnNumber:5},void 0)}),V={root:`woZWPU7X`,preview:`-moeQylm`,previewHidden:`mGT1XdIL`,canvas:`fDA6MU2y`,ready:`UbJiz6U-`},H=`/home/torabek/telegram-tt/src/components/modals/wallet/WalletDiamond.tsx`,_e=g(({size:t})=>{let n=p(),a=o(i),[l,d]=r(),[f,m]=r(),g=a&&!f;if(h(()=>{if(!g)return;let e=n.current,t,r=!1;return T(async()=>{let{setupDiamond:e}=await import(`./diamond-Cu6DYs_T.js`);return{setupDiamond:e}},__vite__mapDeps([0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37]),import.meta.url).then(({setupDiamond:n})=>{r||(t=n(e,d,m))},m),()=>{r=!0,t?.()}},[g]),!g)return e(te,{tgsUrl:c.BlueDiamond,previewUrl:u.BlueDiamond,size:t,play:a,nonInteractive:!a},void 0,!1,{fileName:H,lineNumber:49,columnNumber:7},void 0);let _=Math.round(t*(window.devicePixelRatio||1));return e(`div`,{className:V.root,style:`width: ${t}px; height: ${t}px`,children:[e(`img`,{src:u.BlueDiamond3d,alt:``,draggable:!1,className:s(V.preview,l&&V.previewHidden)},void 0,!1,{fileName:H,lineNumber:64,columnNumber:7},void 0),e(`canvas`,{ref:n,className:s(V.canvas,l&&V.ready),width:_,height:_,style:`width: ${t}px; height: ${t}px`},void 0,!1,{fileName:H,lineNumber:70,columnNumber:7},void 0)]},void 0,!0,{fileName:H,lineNumber:63,columnNumber:5},void 0)}),U={root:`QcfrGLdX`,star:`nDPg-zs5`,star_purple:`-f2S1Tk6`,starPurple:`-f2S1Tk6`},W=`/home/torabek/telegram-tt/src/components/modals/common/SwayingStar.tsx`,G=50;function ve({className:t,color:r,centerShift:i,onMouseMove:a}){let o=n(),c=p(),l=C(e=>{let t=e.currentTarget.getBoundingClientRect(),n=t.left+t.width/2+i[0],r=t.top+t.height/2+i[1],o=e.clientX-n,s=e.clientY-r,l=Math.max(-1,Math.min(1,o/G)),u=Math.max(-1,Math.min(1,s/G)),d=l*40,f=-u*40;m(()=>{c.current.style.transform=`scale(1.1) rotateX(${f}deg) rotateY(${d}deg)`}),a()}),u=C(()=>{m(()=>{c.current.style.transform=``})});return e(`div`,{className:s(U.root,t),onMouseMove:l,onMouseLeave:u,children:e(`div`,{ref:c,className:s(U.star,U[`star_${r}`]),role:`img`,"aria-label":o(`TelegramStars`)},void 0,!1,{fileName:W,lineNumber:60,columnNumber:7},this)},void 0,!1,{fileName:W,lineNumber:55,columnNumber:5},this)}var ye=g(ve),K={root:`cK6KQXnQ`,"ai-egg":`ZP86O9Hy`,aiEgg:`ZP86O9Hy`,title:`xRm-Im3m`,description:`IQdQ9MU9`,particles:`_8ooQ3s8b`,stickerWrapper:`hHs2sTV-`,diamond3d:`tPAJ2-tU`,diamond3D:`tPAJ2-tU`,cocoon:`Rlhm9gZk`},be=new URL(`cocoon-BF0OzgfP.avif`,import.meta.url).href,q=`/home/torabek/telegram-tt/src/components/modals/common/ParticlesHeader.tsx`,J=8*ee,xe=130,Y={centerShift:[0,-36]};function Se({model:t,sticker:n,color:r,title:i,description:a,isDisabled:o,className:c,modelClassName:l,titleClassName:u}){let d=p(),f=p(),m=C(()=>{f.current?.()}),h=C(e=>{f.current=e});return e(`div`,{className:s(K.root,K[t],c),children:[e(ge,{color:r,centerShift:Y.centerShift,isDisabled:o,className:K.particles,onRequestAnimation:h},void 0,!1,{fileName:q,lineNumber:63,columnNumber:7},this),t===`swaying-star`?e(ye,{className:l,color:r,centerShift:Y.centerShift,onMouseMove:m},void 0,!1,{fileName:q,lineNumber:72,columnNumber:9},this):t===`ai-egg`?e(`img`,{src:be,alt:``,role:`presentation`,"aria-hidden":`true`,className:s(K.cocoon,l),draggable:!1,onMouseMove:m},void 0,!1,{fileName:q,lineNumber:79,columnNumber:9},this):t===`diamond-3d`?e(`div`,{className:s(K.diamond3d,l),onMouseMove:m,children:e(_e,{size:xe},void 0,!1,{fileName:q,lineNumber:90,columnNumber:11},this)},void 0,!1,{fileName:q,lineNumber:89,columnNumber:9},this):t===`sticker`&&n&&e(`div`,{ref:d,className:s(K.stickerWrapper,l),style:`width: ${J}px; height: ${J}px`,onMouseMove:m,children:e(E,{containerRef:d,sticker:n,size:J,shouldPreloadPreview:!0,shouldLoop:!0},void 0,!1,{fileName:q,lineNumber:99,columnNumber:11},this)},void 0,!1,{fileName:q,lineNumber:93,columnNumber:9},this),e(`h2`,{className:s(K.title,u),children:i},void 0,!1,{fileName:q,lineNumber:109,columnNumber:7},this),e(`div`,{className:K.description,children:a},void 0,!1,{fileName:q,lineNumber:113,columnNumber:7},this)]},void 0,!0,{fileName:q,lineNumber:62,columnNumber:5},this)}var Ce=g(Se),X={table:`RMEi5Sgb`,cell:`AEl8NMjg`,title:`IypKoG1m`,value:`ZO-KCUSl`,fullWidth:`_1WIqSuNB`,chatItem:`J6it2-iy`,customPeerItem:`hCQ8wSNV`},Z=`/home/torabek/telegram-tt/src/components/modals/common/TableInfo.tsx`,we=g(({tableData:n,className:r,onChatClick:i})=>{let{openChat:a}=f(),o=C(e=>{i?i(e):a({id:e})});if(!n?.length)return;function c(t){return typeof t==`object`&&`chatId`in t?e(O,{peerId:t.chatId,className:X.chatItem,forceShowSelf:!0,withEmojiStatus:t.withEmojiStatus,clickArg:t.chatId,onClick:o},void 0,!1,{fileName:Z,lineNumber:48,columnNumber:9},this):typeof t==`object`&&`customPeer`in t?e(O,{customPeer:t.customPeer,className:s(X.chatItem,X.customPeerItem)},void 0,!1,{fileName:Z,lineNumber:61,columnNumber:9},this):t}return e(`div`,{className:s(X.table,r),children:n.map(([n,r])=>e(t,{children:[!!n&&e(`div`,{className:s(X.cell,X.title),children:n},void 0,!1,{fileName:Z,lineNumber:75,columnNumber:30},void 0),e(`div`,{className:s(X.cell,X.value,!n&&X.fullWidth),children:c(r)},void 0,!1,{fileName:Z,lineNumber:76,columnNumber:11},void 0)]},void 0,!0,{fileName:Z,lineNumber:74,columnNumber:9},void 0))},void 0,!1,{fileName:Z,lineNumber:72,columnNumber:5},void 0)}),Q={root:`FEEwg5rl`,secondary:`_51eeI1vd`,topIcon:`_0fVPMdEi`,premiumGradient:`oEaPoig5`,content:`_7xJ2IMc7`,listItems:`_4Smlf3-h`,listItemTitle:`lPVHA-w3`,separator:`V6iMhrLh`},$=`/home/torabek/telegram-tt/src/components/modals/common/TableAboutModal.tsx`,Te=g(({className:t,isOpen:n,listItemData:r,headerIconName:i,headerIconPremiumGradient:o,header:c,footer:l,buttonText:u,hasBackdrop:f,absoluteCloseButtonColor:p,withSeparator:m,isNativeDialog:h,contentClassName:g,onClose:_,onButtonClick:v})=>e(ne,{isOpen:n,className:s(Q.root,t),contentClassName:s(Q.content,g),hasAbsoluteCloseButton:!0,isNativeDialog:h,absoluteCloseButtonColor:p||(f?`translucent-white`:void 0),onClose:_,children:[i&&e(`div`,{className:s(Q.topIcon,o&&Q.premiumGradient),children:e(a,{name:i},void 0,!1,{fileName:$,lineNumber:65,columnNumber:11},void 0)},void 0,!1,{fileName:$,lineNumber:64,columnNumber:9},void 0),c,e(`div`,{className:Q.listItems,children:r?.map(([t,n,r])=>e(D,{isStatic:!0,multiline:!0,icon:t,className:Q.listItem,children:[e(`span`,{className:s(`title`,Q.listItemTitle),children:n},void 0,!1,{fileName:$,lineNumber:78,columnNumber:15},void 0),e(`span`,{className:`subtitle`,children:r},void 0,!1,{fileName:$,lineNumber:79,columnNumber:15},void 0)]},void 0,!0,{fileName:$,lineNumber:72,columnNumber:13},void 0))},void 0,!1,{fileName:$,lineNumber:69,columnNumber:7},void 0),m&&e(re,{className:Q.separator},void 0,!1,{fileName:$,lineNumber:84,columnNumber:25},void 0),l,!!u&&e(d,{onClick:v||_,children:u},void 0,!1,{fileName:$,lineNumber:87,columnNumber:9},void 0)]},void 0,!0,{fileName:$,lineNumber:54,columnNumber:5},void 0));export{ge as a,_e as i,we as n,A as o,Ce as r,Te as t};
//# sourceMappingURL=TableAboutModal-BTkG5tLh.js.map