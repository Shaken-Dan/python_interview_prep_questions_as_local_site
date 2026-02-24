'use strict';

// Simple client for existing API
const api = {
    async get(url) {
        const res = await fetch(url);
        if (!res.ok) throw new Error(`API error: ${res.status} ${url}`);
        return res.json();
    },
    questions: () => api.get('/api/questions'),
};

const $ = (id) => document.getElementById(id);

const dom = {
    questionList: $('question-list'),
    questionMeta: $('question-meta'),
    questionTitle: $('question-title'),
    answerBody: $('answer-body'),
    divider: $('divider'),
    sidebar: $('sidebar'),
};

let allQuestions = [];

function groupByTopic(questions) {
    const grouped = {};
    questions.forEach((q) => {
        if (!grouped[q.topic]) {
            grouped[q.topic] = {};
        }
        const sub = q.subtopic || 'Общее';
        if (!grouped[q.topic][sub]) {
            grouped[q.topic][sub] = [];
        }
        grouped[q.topic][sub].push(q);
    });
    return grouped;
}

function renderGroupedQuestions(questions) {
    dom.questionList.innerHTML = '';

    if (!questions.length) {
        dom.questionList.innerHTML =
            '<p style="color:var(--text-muted);padding:8px 16px">Вопросы не найдены</p>';
        return;
    }

    const grouped = groupByTopic(questions);
    let index = 0;

    Object.keys(grouped).forEach((topic) => {
        const topicBlock = document.createElement('div');
        topicBlock.className = 'topic-block';
        const topicTitle = document.createElement('div');
        topicTitle.className = 'topic-title';
        topicTitle.textContent = topic;
        topicBlock.appendChild(topicTitle);

        Object.keys(grouped[topic]).forEach((subtopic) => {
            const subBlock = document.createElement('div');
            subBlock.className = 'subtopic-block';
            const subTitle = document.createElement('div');
            subTitle.className = 'subtopic-title';
            subTitle.textContent = subtopic;
            subBlock.appendChild(subTitle);

            const list = document.createElement('div');
            list.className = 'question-list-inner';

            grouped[topic][subtopic].forEach((q) => {
                index += 1;
                const item = document.createElement('div');
                item.className = 'question-list-item';
                item.dataset.id = String(q.id);
                item.innerHTML = `
                    <span class="q-number">${String(index).padStart(2, '0')}</span>
                    <span class="q-title">${q.title}</span>
                `;
                item.addEventListener('click', () => showQuestion(q));
                list.appendChild(item);
            });

            subBlock.appendChild(list);
            topicBlock.appendChild(subBlock);
        });

        dom.questionList.appendChild(topicBlock);
    });
}

function renderFlatList(questions) {
    dom.questionList.innerHTML = '';

    if (!questions.length) {
        dom.questionList.innerHTML =
            '<p style="color:var(--text-muted);padding:8px 16px">Вопросы не найдены</p>';
        return;
    }

    questions.forEach((q, index) => {
        const item = document.createElement('div');
        item.className = 'question-list-item';
        item.dataset.id = String(q.id);
        item.innerHTML = `
            <span class="q-number">${String(index + 1).padStart(2, '0')}</span>
            <span class="q-title">${q.title}</span>
        `;
        item.addEventListener('click', () => showQuestion(q));
        dom.questionList.appendChild(item);
    });
}

function markActive(id) {
    const nodes = dom.questionList.querySelectorAll('.question-list-item');
    nodes.forEach((el) => {
        el.classList.toggle('active', el.dataset.id === String(id));
    });
}

function showQuestion(q) {
    dom.questionMeta.innerHTML = `
        <span class="breadcrumb-topic">${q.topic}</span>
        ${q.subtopic ? ` › ${q.subtopic}` : ''}
    `;
    dom.questionTitle.textContent = q.title;
    dom.answerBody.innerHTML = q.answer_html;
    markActive(q.id);
}

async function loadAllQuestions() {
    dom.questionList.innerHTML =
        '<p style="color:var(--text-muted);padding:8px 16px">Загрузка...</p>';
    const data = await api.questions();
    allQuestions = data.questions || [];
    renderGroupedQuestions(allQuestions);
    if (allQuestions.length) {
        showQuestion(allQuestions[0]);
    }
}

// Resizable sidebar
let isResizing = false;

dom.divider.addEventListener('mousedown', () => {
    isResizing = true;
    document.body.classList.add('resizing');
});

document.addEventListener('mousemove', (e) => {
    if (!isResizing) return;
    const min = 200;
    const max = 600;
    const newWidth = Math.min(max, Math.max(min, e.clientX));
    document.documentElement.style.setProperty('--sidebar-width', `${newWidth}px`);
});

document.addEventListener('mouseup', () => {
    if (!isResizing) return;
    isResizing = false;
    document.body.classList.remove('resizing');
});

(async function init() {
    try {
        await loadAllQuestions();
    } catch (e) {
        console.error(e);
        dom.questionList.innerHTML =
            '<p style="color:var(--danger);padding:8px 16px">Ошибка загрузки вопросов</p>';
    }
})();