/**
 * LLM Quickstart - 网站交互功能
 * 包括：平滑滚动、导航高亮、打字动画、滚动渐入、项目数据
 */

'use strict';

// ============================================
// 项目数据
// ============================================
const PROJECTS = [
  {
    name: 'vllm-desktop',
    tag: '🚀 高性能推理',
    tagClass: 'tag-inference',
    desc: '带 WebUI 的 vLLM 桌面端，高吞吐量 LLM 推理服务，支持多 GPU 张量并行。',
    stars: '4.2k',
    memory: '8GB',
    cuda: '必需'
  },
  {
    name: 'ollama-webui',
    tag: '🎨 交互界面',
    tagClass: 'tag-interface',
    desc: 'Ollama 的现代化 Web 界面，交互式聊天、模型管理和参数调节。',
    stars: '8.7k',
    memory: '4GB',
    cuda: '可选'
  },
  {
    name: 'text-generation-webui',
    tag: '🛠️ 模型管理',
    tagClass: 'tag-management',
    desc: '多功能文本生成 Web 界面，支持模型加载、对话、微调与推理。',
    stars: '12k',
    memory: '6GB',
    cuda: '推荐'
  },
  {
    name: 'langchain-chatbot',
    tag: '🤖 对话引擎',
    tagClass: 'tag-dialogue',
    desc: '基于 LangChain 的智能对话系统，支持 RAG、多轮对话与插件扩展。',
    stars: '3.1k',
    memory: '4GB',
    cuda: '可选'
  },
  {
    name: 'stable-diffusion-webui',
    tag: '🎨 图像生成',
    tagClass: 'tag-image',
    desc: 'Stable Diffusion Web 界面，文生图、图生图、ControlNet 扩展支持。',
    stars: '15k',
    memory: '8GB',
    cuda: '必需'
  },
  {
    name: 'whisper-transcribe',
    tag: '🎙️ 语音识别',
    tagClass: 'tag-speech',
    desc: 'OpenAI Whisper 语音转文字，支持多语言、实时转录与批量处理。',
    stars: '2.8k',
    memory: '2GB',
    cuda: '可选'
  },
  {
    name: 'llama-cpp-python',
    tag: '📦 轻量推理',
    tagClass: 'tag-lightweight',
    desc: '纯 CPU 可运行的 LLM 推理库，支持 GGUF 模型，量化推理优化。',
    stars: '5.6k',
    memory: '2GB',
    cuda: '否'
  },
  {
    name: 'fastchat',
    tag: '⚡ 多模型',
    tagClass: 'tag-multi',
    desc: '多模型分布式推理平台，支持模型 worker 扩展、并发请求与监控。',
    stars: '3.5k',
    memory: '8GB',
    cuda: '推荐'
  }
];

// ============================================
// DOM 元素引用
// ============================================
const elements = {
  navbar: document.getElementById('navbar'),
  navLinks: document.getElementById('navLinks'),
  navToggle: document.getElementById('navToggle'),
  projectsGrid: document.getElementById('projectsGrid'),
  terminalBody: document.getElementById('terminalBody'),
  allFadeIn: document.querySelectorAll('.fade-in'),
  allNavLinks: document.querySelectorAll('.nav-link'),
  statNumbers: document.querySelectorAll('.stat-number[data-target]')
};

// ============================================
// 1. 导航栏 - 移动端菜单切换
// ============================================
function initNavToggle() {
  if (!elements.navToggle || !elements.navLinks) return;

  elements.navToggle.addEventListener('click', () => {
    const isOpen = elements.navLinks.classList.toggle('open');
    elements.navToggle.classList.toggle('active');
    elements.navToggle.setAttribute('aria-expanded', isOpen);
  });

  // 点击链接后关闭菜单
  elements.allNavLinks.forEach(link => {
    link.addEventListener('click', () => {
      elements.navLinks.classList.remove('open');
      elements.navToggle.classList.remove('active');
    });
  });

  // 点击外部区域关闭菜单
  document.addEventListener('click', (e) => {
    if (!elements.navbar.contains(e.target)) {
      elements.navLinks.classList.remove('open');
      elements.navToggle.classList.remove('active');
    }
  });
}

// ============================================
// 2. 导航栏 - 滚动高亮与样式
// ============================================
function initNavScroll() {
  const sections = document.querySelectorAll('section[id]');
  const navLinks = elements.allNavLinks;

  function updateActiveLink() {
    const scrollPos = window.scrollY + 120;

    // 更新导航高亮
    let current = '';
    sections.forEach(section => {
      const top = section.offsetTop;
      const bottom = top + section.offsetHeight;
      if (scrollPos >= top && scrollPos < bottom) {
        current = section.getAttribute('id');
      }
    });

    navLinks.forEach(link => {
      link.classList.toggle('active', link.getAttribute('href') === '#' + current);
    });

    // 导航栏背景
    elements.navbar.classList.toggle('scrolled', window.scrollY > 50);
  }

  window.addEventListener('scroll', updateActiveLink, { passive: true });
  updateActiveLink(); // 初始状态
}

// ============================================
// 3. 终端打字动画效果
// ============================================
function initTerminalAnimation() {
  if (!elements.terminalBody) return;

  const lines = elements.terminalBody.querySelectorAll('.line');
  let index = 0;

  function showNextLine() {
    if (index >= lines.length) return;

    const line = lines[index];
    line.classList.remove('hidden');

    // 如果是命令行的 cmd 部分，逐个字母显示
    const cmdSpan = line.querySelector('.cmd');
    if (cmdSpan) {
      const fullText = cmdSpan.textContent;
      cmdSpan.textContent = '';
      let charIndex = 0;

      function typeChar() {
        if (charIndex < fullText.length) {
          cmdSpan.textContent += fullText[charIndex];
          charIndex++;
          setTimeout(typeChar, 40 + Math.random() * 60);
        } else {
          // 命令打完，等一会儿显示下一行
          setTimeout(() => {
            index++;
            showNextLine();
          }, 500);
        }
      }

      typeChar();
    } else {
      // 普通输出行
      const delay = line.classList.contains('highlight') ? 800 : 300;
      setTimeout(() => {
        index++;
        showNextLine();
      }, delay);
    }
  }

  // 使用 IntersectionObserver 触发终端动画
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        // 先全部隐藏再开始
        lines.forEach(l => l.classList.add('hidden'));
        index = 0;
        setTimeout(showNextLine, 500);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.3 });

  observer.observe(elements.terminalBody);
}

// ============================================
// 4. 滚动渐入动画 (IntersectionObserver)
// ============================================
function initScrollFadeIn() {
  if (!('IntersectionObserver' in window)) {
    // 降级：直接显示所有元素
    elements.allFadeIn.forEach(el => el.classList.add('visible'));
    return;
  }

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  }, {
    threshold: 0.1,
    rootMargin: '0px 0px -60px 0px'
  });

  elements.allFadeIn.forEach(el => observer.observe(el));
}

// ============================================
// 5. 数字递增动画
// ============================================
function initCountUp() {
  if (!elements.statNumbers.length) return;

  let hasRun = false;

  function animateNumbers() {
    if (hasRun) return;
    const triggerPoint = elements.statNumbers[0].getBoundingClientRect().top;
    if (triggerPoint > window.innerHeight && triggerPoint > 0) return;

    hasRun = true;

    elements.statNumbers.forEach(counter => {
      const target = parseInt(counter.getAttribute('data-target'), 10);
      if (isNaN(target)) return;

      // 随机加一些值让动画更真实（15+ -> ~18, 99 -> 99, 100 -> 100）
      const actualTarget = target + (target === 15 ? Math.floor(Math.random() * 5) + 2 : 0);

      let current = 0;
      const increment = Math.ceil(actualTarget / 40);
      const duration = 1500;
      const stepTime = Math.floor(duration / 40);

      function updateCount() {
        current += increment;
        if (current >= actualTarget) {
          counter.textContent = actualTarget + (target === 15 ? '+' : '%');
          return;
        }
        counter.textContent = current;
        setTimeout(updateCount, stepTime);
      }

      updateCount();
    });
  }

  window.addEventListener('scroll', animateNumbers, { passive: true });
  // 也检查一次初始状态
  setTimeout(animateNumbers, 500);
}

// ============================================
// 6. 渲染项目卡片
// ============================================
function renderProjects() {
  if (!elements.projectsGrid) return;

  elements.projectsGrid.innerHTML = PROJECTS.map((proj, i) => `
    <div class="project-card fade-in" style="--delay: ${i % 4}">
      <div class="project-card-header">
        <span class="project-name">${proj.name}</span>
        <span class="project-tag ${proj.tagClass}">${proj.tag}</span>
      </div>
      <p class="project-desc">${proj.desc}</p>
      <div class="project-meta">
        <span>⭐ ${proj.stars}</span>
        <span>💾 ${proj.memory}</span>
        <span>🔧 CUDA: ${proj.cuda}</span>
      </div>
    </div>
  `).join('');

  // 重新初始化渐入观察（因为新渲染的卡片）
  initScrollFadeIn();
}

// ============================================
// 7. 平滑滚动增强（兼容不支持 scroll-behavior 的浏览器）
// ============================================
function initSmoothScroll() {
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      const targetId = this.getAttribute('href');
      if (targetId === '#') return;

      const target = document.querySelector(targetId);
      if (!target) return;

      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });
}

// ============================================
// 8. 键盘快捷键支持
// ============================================
function initKeyboard() {
  document.addEventListener('keydown', (e) => {
    // Escape: 关闭移动端菜单
    if (e.key === 'Escape') {
      elements.navLinks.classList.remove('open');
      elements.navToggle.classList.remove('active');
    }
  });
}

// ============================================
// 初始化
// ============================================
function init() {
  initNavToggle();
  initNavScroll();
  initSmoothScroll();
  initScrollFadeIn();
  renderProjects();
  initCountUp();
  initTerminalAnimation();
  initKeyboard();
}

// DOM 就绪后启动
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}
