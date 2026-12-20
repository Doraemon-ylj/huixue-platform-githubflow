// 慧学平台前端逻辑：通过后端 API 加载题库与成绩数据。
const API_BASE = 'http://127.0.0.1:5000';

const TYPE_LABELS = {single: '单选', multiple: '多选', judge: '判断题'};

function typeLabel(type) {
    return TYPE_LABELS[type] || type;
}

async function fetchJson(url) {
    const resp = await fetch(url);
    if (!resp.ok) {
        throw new Error(`接口请求失败: ${resp.status}`);
    }
    return resp.json();
}

async function loadQuestions() {
    const body = await fetchJson(`${API_BASE}/api/questions`);
    const tbody = document.querySelector('#question-table tbody');
    tbody.innerHTML = body.data.map(q => `
        <tr>
            <td>${q.id}</td>
            <td>${typeLabel(q.type)}</td>
            <td>${q.stem}</td>
            <td>${q.module}</td>
        </tr>
    `).join('');
}

async function loadScores() {
    const body = await fetchJson(`${API_BASE}/api/reports/scores`);
    const summary = document.getElementById('score-summary');
    summary.innerHTML = `
        <div class="card">参考人数<span class="num">${body.student_count}</span></div>
        <div class="card">平均分<span class="num">${body.average}</span></div>
        <div class="card">最高分<span class="num">${body.max}</span></div>
        <div class="card">最低分<span class="num">${body.min}</span></div>
    `;
    const tbody = document.querySelector('#score-table tbody');
    tbody.innerHTML = body.details.map(r => `
        <tr>
            <td>${r.student_id}</td>
            <td>${r.name}</td>
            <td>${r.course}</td>
            <td>${r.score}</td>
        </tr>
    `).join('');
}

document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
        tab.classList.add('active');
        document.getElementById(tab.dataset.tab).classList.add('active');
    });
});

loadQuestions().catch(err => console.error(err.message));
loadScores().catch(err => console.error(err.message));
