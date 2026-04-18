/* dashboard/static/dashboard/js/main.js */

// ==========================================
// 1. INICIALIZAÇÃO E NAVEGAÇÃO SPA
// ==========================================

// Inicializar Ícones Lucide
document.addEventListener("DOMContentLoaded", () => {
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
});

// Lógica de Navegação da Single Page Application
function navigate(pageId) {
    document.querySelectorAll('.page-view').forEach(page => page.classList.remove('active'));
    document.getElementById('view-' + pageId).classList.add('active');
    
    document.querySelectorAll('.nav-item').forEach(nav => {
        nav.classList.remove('active', 'bg-slate-50', 'text-blue-600', 'border-r', 'border-blue-600', 'font-semibold');
    });
    
    const activeNav = document.getElementById('nav-' + pageId);
    if(activeNav) {
        activeNav.classList.add('active', 'text-blue-600', 'bg-blue-50/50');
    }

    document.querySelector('main').scrollTo(0,0);
}

// Função para alternar o menu lateral
function toggleSidebar() {
    const sidebar = document.getElementById('desktop-sidebar');
    const toggle = document.getElementById('sidebar-toggle');
    
    if (!sidebar) return;
    
    const isHidden = sidebar.classList.contains('collapsed');
    
    if (isHidden) {
        // Expandir sidebar
        sidebar.classList.remove('collapsed', 'w-16');
        sidebar.classList.add('w-64');
        document.querySelectorAll('.sidebar-text').forEach(el => el.classList.remove('hidden'));
        toggle.innerHTML = '<i data-lucide="chevron-left" class="w-4 h-4"></i>';
    } else {
        // Colapsar sidebar
        sidebar.classList.add('collapsed', 'w-16');
        sidebar.classList.remove('w-64');
        document.querySelectorAll('.sidebar-text').forEach(el => el.classList.add('hidden'));
        toggle.innerHTML = '<i data-lucide="chevron-right" class="w-4 h-4"></i>';
    }
    
    // Reinicializar ícones Lucide
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

// ==========================================
// 2. CONFIGURAÇÃO DOS GRÁFICOS (CHART.JS)
// ==========================================

// Plugin customizado para desenhar a Linha de Defuzzificação (Crisp Value)
const fuzzyResultPlugin = {
    id: 'fuzzyResult',
    afterDatasetsDraw: (chart) => {
        const pluginOpts = chart.config.options.plugins.fuzzyResult;
        if (!pluginOpts || pluginOpts.value === undefined) return;
        
        const xVal = pluginOpts.value;
        const ctx = chart.ctx;
        const xAxis = chart.scales.x;
        const yAxis = chart.scales.y;
        
        const xPx = xAxis.getPixelForValue(xVal);
        
        ctx.save();
        
        // Desenhar a linha vertical
        ctx.beginPath();
        ctx.moveTo(xPx, yAxis.top);
        ctx.lineTo(xPx, yAxis.bottom);
        ctx.lineWidth = 3;
        ctx.strokeStyle = '#0f172a';
        ctx.stroke();
        
        // Desenhar o fundo da caixa de texto
        ctx.fillStyle = '#0f172a';
        ctx.fillRect(xPx - 40, yAxis.top - 20, 80, 20);
        
        // Desenhar o texto
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 10px Inter';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(`Result: ${xVal.toFixed(2)}`, xPx, yAxis.top - 10);
        
        ctx.restore();
    }
};

if (typeof Chart !== 'undefined') {
    Chart.register(fuzzyResultPlugin);
}

// ==========================================
// 3. BASE DE DADOS FUZZY E REGRAS
// ==========================================

// Função de Pertinência Triangular (trimf)
function trimf(x, a, b, c) {
    return Math.max(Math.min((x - a) / (b - a || 1), (c - x) / (c - b || 1)), 0);
}

// Converte hex (#rrggbb) para rgba com alpha
function hexToRgba(hex, alpha) {
    if (!hex) return `rgba(0,0,0,${alpha})`;
    hex = hex.replace('#', '');
    if (hex.length === 3) {
        hex = hex.split('').map(ch => ch + ch).join('');
    }
    const bigint = parseInt(hex, 16);
    const r = (bigint >> 16) & 255;
    const g = (bigint >> 8) & 255;
    const b = bigint & 255;
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

const fuzzyInputsConfig = [
    { id: 'stress', title: 'Stress Level', domain: 10, sets: [
        { label: 'Low', pts: [0, 0, 5], color: '#10b981', bg: 'rgba(16, 185, 129, 0.1)' },
        { label: 'Medium', pts: [3.5, 5, 7.5], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)' },
        { label: 'High', pts: [6, 10, 10], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)' }
    ]},
    { id: 'anxiety', title: 'Anxiety Score', domain: 10, sets: [
        { label: 'Low', pts: [0, 0, 3], color: '#10b981', bg: 'rgba(16, 185, 129, 0.1)' },
        { label: 'Medium', pts: [1.5, 3.5, 6], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)' },
        { label: 'High', pts: [4.5, 10, 10], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)' }
    ]},
    { id: 'depression', title: 'Depression Score', domain: 10, sets: [
        { label: 'Low', pts: [0, 0, 2.5], color: '#10b981', bg: 'rgba(16, 185, 129, 0.1)' },
        { label: 'Medium', pts: [1, 2.5, 4.5], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)' },
        { label: 'High', pts: [3.5, 10, 10], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)' }
    ]},
    { id: 'exam_press', title: 'Exam Pressure', domain: 10, sets: [
        { label: 'Low', pts: [0, 0, 4.5], color: '#10b981', bg: 'rgba(16, 185, 129, 0.1)' },
        { label: 'Medium', pts: [3, 5.5, 8], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)' },
        { label: 'High', pts: [6.5, 10, 10], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)' }
    ]},
    { id: 'study_hrs', title: 'Study Hours', domain: 10, sets: [
        { label: 'Low', pts: [0, 0, 4.5], color: '#10b981', bg: 'rgba(16, 185, 129, 0.1)' },
        { label: 'Medium', pts: [3, 5.5, 8], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)' },
        { label: 'High', pts: [7, 10, 10], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)' }
    ]},
    { id: 'sleep', title: 'Sleep Hours', domain: 10, sets: [
        { label: 'Poor', pts: [0, 0, 4.5], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)' },
        { label: 'Moderate', pts: [3.5, 5.5, 7.5], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)' },
        { label: 'Good', pts: [6, 10, 10], color: '#10b981', bg: 'rgba(16, 185, 129, 0.1)' }
    ]},
    { id: 'support', title: 'Social Support', domain: 10, sets: [
        { label: 'Poor', pts: [0, 0, 3.5], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)' },
        { label: 'Moderate', pts: [2, 4.5, 7], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)' },
        { label: 'Good', pts: [5, 10, 10], color: '#10b981', bg: 'rgba(16, 185, 129, 0.1)' }
    ]},
    { id: 'physical', title: 'Physical Activity', domain: 10, sets: [
        { label: 'Poor', pts: [0, 0, 4], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)' },
        { label: 'Moderate', pts: [2, 5, 8], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)' },
        { label: 'Good', pts: [6, 10, 10], color: '#10b981', bg: 'rgba(16, 185, 129, 0.1)' }
    ]}
];

const fuzzyOutputsConfig = [
    { id: 'burnout', title: 'Burnout Score', domain: 10, sets: [
        { label: 'Low', pts: [0, 0, 3], color: '#10b981', bg: 'rgba(16, 185, 129, 0.5)' },
        { label: 'Medium', pts: [2, 4, 6], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.5)' },
        { label: 'High', pts: [5.5, 7.5, 10], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.5)' }
    ]},
    { id: 'mh', title: 'Mental Health Index', domain: 10, sets: [
        { label: 'Poor', pts: [0, 0, 6], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.5)' },
        { label: 'Moderate', pts: [4, 6, 8], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.5)' },
        { label: 'Good', pts: [6.5, 10, 10], color: '#10b981', bg: 'rgba(16, 185, 129, 0.5)' }
    ]},
    { id: 'dropout', title: 'Dropout Risk', domain: 10, sets: [
        { label: 'Low', pts: [0, 0, 2.5], color: '#10b981', bg: 'rgba(16, 185, 129, 0.5)' },
        { label: 'Medium', pts: [1.5, 3, 5], color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.5)' },
        { label: 'High', pts: [3.5, 5.5, 10], color: '#ef4444', bg: 'rgba(239, 68, 68, 0.5)' }
    ]}
];

// ==========================================
// 4. RENDERIZAÇÃO DOS GRÁFICOS E SIMULADOR
// ==========================================

function renderInputCharts() {
    const container = document.getElementById('input-charts-container');
    if(!container) return;
    
    fuzzyInputsConfig.forEach(cfg => {
        const wrapper = document.createElement('div');
        wrapper.className = "bg-white p-4 rounded-xl border border-slate-200 shadow-sm h-64 relative";
        const canvas = document.createElement('canvas');
        wrapper.appendChild(canvas);
        container.appendChild(wrapper);

        const labels = [];
        const datasets = cfg.sets.map(set => ({
            label: set.label, data: [], borderColor: set.color, backgroundColor: set.bg, borderWidth: 2, fill: true, pointRadius: 0, tension: 0
        }));
        for(let i=0; i<=cfg.domain; i+=0.1) {
            labels.push(i.toFixed(1));
            cfg.sets.forEach((set, idx) => datasets[idx].data.push(trimf(i, set.pts[0], set.pts[1], set.pts[2])));
        }
        new Chart(canvas.getContext('2d'), {
            type: 'line',
            data: { labels: labels, datasets: datasets },
            options: { responsive: true, maintainAspectRatio: false, plugins: { title: { display: true, text: cfg.title }, legend: { position: 'bottom', labels: { boxWidth: 10, font: {size: 10} } } }, scales: { x: { grid: { display: false } }, y: { min: 0, max: 1.05 } } }
        });
    });
}

function renderOutputCharts() {
    const container = document.getElementById('output-charts-container');
    if(!container) return;
    
    fuzzyOutputsConfig.forEach(cfg => {
        const wrapper = document.createElement('div');
        wrapper.className = "bg-white p-4 rounded-xl border border-slate-200 shadow-sm h-64 relative";
        const canvas = document.createElement('canvas');
        wrapper.appendChild(canvas);
        container.appendChild(wrapper);

        const labels = [];
        const datasets = cfg.sets.map(set => ({
            label: set.label, data: [], borderColor: set.color, backgroundColor: set.bg, borderWidth: 2, fill: true, pointRadius: 0, tension: 0
        }));
        for(let i=0; i<=cfg.domain; i+=0.1) {
            labels.push(i.toFixed(1));
            cfg.sets.forEach((set, idx) => datasets[idx].data.push(trimf(i, set.pts[0], set.pts[1], set.pts[2])));
        }
        new Chart(canvas.getContext('2d'), {
            type: 'line',
            data: { labels: labels, datasets: datasets },
            options: { responsive: true, maintainAspectRatio: false, plugins: { title: { display: true, text: cfg.title }, legend: { position: 'bottom', labels: { boxWidth: 10, font: {size: 10} } } }, scales: { x: { grid: { display: false } }, y: { min: 0, max: 1.05 } } }
        });
    });
}

let simCharts = {};

function initSimCharts() {
    fuzzyOutputsConfig.forEach(c => {
        const el = document.getElementById(`sim_chart_${c.id}`);
        if(!el) return;
        const ctx = el.getContext('2d');
        simCharts[c.id] = new Chart(ctx, {
            type: 'line',
            data: { datasets: [] }, 
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: { duration: 0 },
                layout: { padding: { top: 25 } },
                plugins: {
                    title: { display: true, text: c.title, font: {family: 'Inter', size: 14}, color: '#1e293b' },
                    legend: { display: false },
                    tooltip: { enabled: false },
                    fuzzyResult: { value: 0 } 
                },
                scales: {
                    x: { type: 'linear', min: 0, max: 10, ticks: { stepSize: 1 } },
                    y: { min: 0, max: 1.05, ticks: { stepSize: 0.5 } }
                }
            }
        });
    });
}

// ==========================================
// 5. MOTOR DE INFERÊNCIA FUZZY (MAMDANI)
// ==========================================

function fuzzify(varId, val, configList) {
    const cfg = configList.find(c => c.id === varId);
    let res = {};
    cfg.sets.forEach(s => {
        res[s.label.toLowerCase()] = trimf(val, s.pts[0], s.pts[1], s.pts[2]);
    });
    return res;
}

function defuzzify(activations, outputConfig) {
    let num = 0, den = 0;
    for(let xi = 0; xi <= 100000; xi++) {
        let x = xi / 10000;  // 0.0000, 0.0001, 0.0002, ..., 10.0000
        let max_mu = 0;
        outputConfig.sets.forEach(set => {
            const termName = set.label.toLowerCase();
            const act = activations[termName] || 0;
            const mu = trimf(x, set.pts[0], set.pts[1], set.pts[2]);
            const cut = Math.min(mu, act); 
            max_mu = Math.max(max_mu, cut);
        });
        num += x * max_mu;
        den += max_mu;
    }
    if (den === 0) return 5.0; 
    return num / den;
}

function updateOutputGraphs(crispVals, ruleActivations) {
    const chartData = [
        { id: 'burnout', crisp: crispVals.burnout, cfg: fuzzyOutputsConfig[0] },
        { id: 'mh', crisp: crispVals.mh, cfg: fuzzyOutputsConfig[1] },
        { id: 'dropout', crisp: crispVals.dropout, cfg: fuzzyOutputsConfig[2] }
    ];

    chartData.forEach(c => {
        const chart = simCharts[c.id];
        if(!chart) return;
        const datasets = [];

        c.cfg.sets.forEach(set => {
            const termName = set.label.toLowerCase();
            const activation = (ruleActivations && ruleActivations[c.id] && typeof ruleActivations[c.id][termName] !== 'undefined') ? ruleActivations[c.id][termName] : 0;

            const outlineData = [], filledData = [];
            for (let i = 0; i <= 10; i += 0.1) {
                const yRaw = trimf(i, set.pts[0], set.pts[1], set.pts[2]);
                outlineData.push({ x: i, y: yRaw });
                filledData.push({ x: i, y: Math.min(yRaw, activation) });
            }

            // Background alpha scaled by activation (min alpha small so low activations remain visible)
            const fillAlpha = Math.max(0.06, Math.min(0.8, 0.12 + activation * 0.7));
            const fillColor = hexToRgba(set.color, fillAlpha);
            const outlineColor = hexToRgba(set.color, 0.85);

            // Preenchimento (atrás)
            datasets.push({
                label: set.label,
                data: filledData,
                borderColor: set.color,
                backgroundColor: fillColor,
                borderWidth: 2,
                fill: true,
                pointRadius: 0,
                tension: 0,
                order: 1
            });

            // Contorno (sobreposição, tracejado)
            datasets.push({
                label: set.label + ' (Contorno)',
                data: outlineData,
                borderColor: outlineColor,
                borderWidth: 1.5,
                borderDash: [6, 4],
                fill: false,
                pointRadius: 0,
                tension: 0,
                order: 2
            });
        });

        chart.data.datasets = datasets;
        chart.config.options.plugins.fuzzyResult.value = c.crisp;
        chart.update();
    });
}

function runInferenceEngine() {
    const uiElements = {
        numberInputs: {
            stress: document.getElementById('num_stress'), anx: document.getElementById('num_anx'),
            dep: document.getElementById('num_dep'), exam: document.getElementById('num_exam'),
            study: document.getElementById('num_study'), sleep: document.getElementById('num_sleep'),
            social: document.getElementById('num_social'), phys: document.getElementById('num_phys')
        },
        crisp: {
            burnout: document.getElementById('res_burnout'), mh: document.getElementById('res_mh'),
            dropout: document.getElementById('res_dropout')
        }
    };

    if(!uiElements.numberInputs.stress) return; // Proteção se a página não estiver carregada

    // Coletar os valores dos inputs
    let v = {};
    for (let key in uiElements.numberInputs) {
        let parsed = parseFloat(uiElements.numberInputs[key].value);
        v[key] = isNaN(parsed) ? 0 : parsed;
    }

    // Mapear os nomes dos inputs para os nomes esperados pelo endpoint
    const payload = {
        stress_level: v.stress,
        anxiety_score: v.anx,
        depression_score: v.dep,
        exam_pressure: v.exam,
        study_hours_per_day: v.study,
        sleep_hours: v.sleep,
        social_support: v.social,
        physical_activity: v.phys
    };

    // Chamar o endpoint Django que executa fuzzyf.py
    fetch('/api/fuzzy-inference/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')  // Django CSRF protection
        },
        body: JSON.stringify(payload)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'sucesso') {
            const c_burnout = data.burnout_score;
            const c_mh = data.mental_health_index;
            const c_dropout = data.dropout_risk;
            const risk_level = data.risk_level;

            // Calcular ativações dos triângulos baseado no valor crisp
            const activations = {
                burnout: {},
                mh: {},
                dropout: {}
            };
            
            // Para cada output, calcular a pertinência do valor crisp em cada triângulo
            fuzzyOutputsConfig[0].sets.forEach(set => {
                activations.burnout[set.label.toLowerCase()] = trimf(c_burnout, set.pts[0], set.pts[1], set.pts[2]);
            });
            
            fuzzyOutputsConfig[1].sets.forEach(set => {
                activations.mh[set.label.toLowerCase()] = trimf(c_mh, set.pts[0], set.pts[1], set.pts[2]);
            });
            
            fuzzyOutputsConfig[2].sets.forEach(set => {
                activations.dropout[set.label.toLowerCase()] = trimf(c_dropout, set.pts[0], set.pts[1], set.pts[2]);
            });

            // Atualizar Cartões Crisp
            uiElements.crisp.burnout.innerText = c_burnout.toFixed(3);
            uiElements.crisp.burnout.className = `text-4xl font-extrabold relative z-10 transition-colors ${c_burnout > 6 ? 'text-red-600' : c_burnout > 3.5 ? 'text-amber-500' : 'text-emerald-600'}`;
            
            uiElements.crisp.mh.innerText = c_mh.toFixed(3);
            uiElements.crisp.mh.className = `text-4xl font-extrabold relative z-10 transition-colors ${c_mh < 4 ? 'text-red-600' : c_mh < 6.5 ? 'text-amber-500' : 'text-emerald-600'}`;
            
            uiElements.crisp.dropout.innerText = c_dropout.toFixed(3);
            uiElements.crisp.dropout.className = `text-4xl font-extrabold relative z-10 transition-colors ${c_dropout > 5 ? 'text-red-600' : c_dropout > 2.5 ? 'text-amber-500' : 'text-emerald-600'}`;

            // Atualizar gráficos com as ativações dos triângulos
            updateOutputGraphs({ burnout: c_burnout, mh: c_mh, dropout: c_dropout }, activations);

            // Classificação Final
            let badge = document.getElementById('final_fusion_badge');
            if (c_burnout <= 3.0) {
                badge.innerText = "Risco Baixo (Low)";
                badge.className = "z-10 px-6 py-3 rounded-xl font-bold text-lg uppercase tracking-wider border-2 text-center w-full md:w-auto shadow-[0_0_15px_rgba(16,185,129,0.3)] transition-all duration-300 bg-emerald-500/10 border-emerald-500/50 text-emerald-400";
            } else if (c_burnout <= 6.0) {
                badge.innerText = "Risco Médio (Medium)";
                badge.className = "z-10 px-6 py-3 rounded-xl font-bold text-lg uppercase tracking-wider border-2 text-center w-full md:w-auto shadow-[0_0_15px_rgba(245,158,11,0.3)] transition-all duration-300 bg-amber-500/10 border-amber-500/50 text-amber-400";
            } else {
                badge.innerText = "Risco Alto (High)";
                badge.className = "z-10 px-6 py-3 rounded-xl font-bold text-lg uppercase tracking-wider border-2 text-center w-full md:w-auto shadow-[0_0_15px_rgba(239,68,68,0.5)] transition-all duration-300 bg-red-500/20 border-red-500/50 text-red-400";
            }
        } else {
            console.error('Erro na inferência:', data.mensagem);
            alert('Erro ao processar a inferência: ' + data.mensagem);
        }
    })
    .catch(error => {
        console.error('Erro na requisição:', error);
        alert('Erro de conexão com o servidor: ' + error);
    });
}

// Função auxiliar para obter o token CSRF do Django
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// ==========================================
// 6. EVENT LISTENERS E STARTUP
// ==========================================

document.addEventListener("DOMContentLoaded", () => {
    renderInputCharts();
    renderOutputCharts();
    initSimCharts();

    const sliders = {
        stress: document.getElementById('inp_stress'), anx: document.getElementById('inp_anx'),
        dep: document.getElementById('inp_dep'), exam: document.getElementById('inp_exam'),
        study: document.getElementById('inp_study'), sleep: document.getElementById('inp_sleep'),
        social: document.getElementById('inp_social'), phys: document.getElementById('inp_phys')
    };
    
    const numberInputs = {
        stress: document.getElementById('num_stress'), anx: document.getElementById('num_anx'),
        dep: document.getElementById('num_dep'), exam: document.getElementById('num_exam'),
        study: document.getElementById('num_study'), sleep: document.getElementById('num_sleep'),
        social: document.getElementById('num_social'), phys: document.getElementById('num_phys')
    };

    for (let key in sliders) {
        const slider = sliders[key];
        const numInput = numberInputs[key];
        
        if(!slider || !numInput) continue;

        slider.addEventListener('input', (e) => {
            numInput.value = parseFloat(e.target.value).toFixed(2);
            runInferenceEngine();
        });

        numInput.addEventListener('input', (e) => {
            let val = parseFloat(e.target.value);
            if(!isNaN(val)) {
                slider.value = val;
                runInferenceEngine();
            }
        });

        numInput.addEventListener('change', (e) => {
            let val = parseFloat(e.target.value);
            if(isNaN(val)) val = 0;
            if(val < 0) val = 0;
            if(val > 10) val = 10;
            numInput.value = val.toFixed(2);
            slider.value = val;
            runInferenceEngine();
        });
    }
    
    // Disparar o motor na primeira vez que a página carrega
    runInferenceEngine();
});