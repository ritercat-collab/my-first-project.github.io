// Утилита для throttle
function throttle(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Определяем мобильное устройство
const isMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent) || window.innerWidth <= 768;

// Эффект прокрутки для навигации (оптимизировано)
const handleNavbarScroll = throttle(() => {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
    } else {
        navbar.classList.remove('scrolled');
    }
}, isMobile ? 50 : 10); // Больше задержка на мобильных

window.addEventListener('scroll', handleNavbarScroll, { passive: true });

// Мобильное меню
const navToggle = document.getElementById('navToggle');
const navMenu = document.getElementById('navMenu');
const navLinks = document.querySelectorAll('.nav-link');

if (navToggle) {
    navToggle.addEventListener('click', () => {
        if (navMenu) {
            navMenu.classList.toggle('active');
        }
        navToggle.classList.toggle('active');
    });
}

// Закрытие меню при клике на ссылку
navLinks.forEach(link => {
    link.addEventListener('click', () => {
        if (navMenu) {
            navMenu.classList.remove('active');
        }
        if (navToggle) {
            navToggle.classList.remove('active');
        }
    });
});

// Плавная прокрутка
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        const href = this.getAttribute('href');
        if (href !== '#' && href.length > 1) {
            e.preventDefault();
            const target = document.querySelector(href);
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        }
    });
});

// Активная ссылка в навигации при прокрутке (оптимизировано)
const sections = document.querySelectorAll('section[id]');

function highlightNavigation() {
    if (isMobile) return; // Отключаем на мобильных для производительности
    
    const scrollY = window.pageYOffset;
    const windowHeight = window.innerHeight;

    // Удаляем активный класс со всех ссылок
    navLinks.forEach(link => link.classList.remove('active'));

    // Находим текущую секцию
    for (let i = sections.length - 1; i >= 0; i--) {
        const section = sections[i];
        const sectionHeight = section.offsetHeight;
        const sectionTop = section.offsetTop - 100;
        const sectionId = section.getAttribute('id');

        if (scrollY >= sectionTop && scrollY < sectionTop + sectionHeight) {
            const navLink = document.querySelector(`.nav-link[href="#${sectionId}"]`);
            navLink?.classList.add('active');
            break;
        }
    }
}

const handleHighlightScroll = throttle(highlightNavigation, isMobile ? 200 : 100);
if (!isMobile) {
    window.addEventListener('scroll', handleHighlightScroll, { passive: true });
}

// Обработка формы контактов
const contactForm = document.getElementById('contactForm');
const formStatus = document.getElementById('form-status');

if (contactForm) {
    // Проверяем, работаем ли мы на Netlify или локально
    const isNetlify = window.location.hostname.includes('netlify.app') || 
                     window.location.hostname.includes('netlify.com');
    
    contactForm.addEventListener('submit', async function(e) {
        // Получаем данные формы
        const nameInput = document.getElementById('name');
        const emailInput = document.getElementById('email');
        const messageInput = document.getElementById('message');
        
        if (!nameInput || !emailInput || !messageInput) {
            return;
        }
        
        const formData = {
            name: nameInput.value.trim(),
            email: emailInput.value.trim(),
            message: messageInput.value.trim()
        };

        // Валидация
        if (!formData.name || !formData.email || !formData.message) {
            e.preventDefault();
            showFormStatus('Пожалуйста, заполните все поля формы.', 'error');
            return;
        }

        // Простая валидация email
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(formData.email)) {
            e.preventDefault();
            showFormStatus('Пожалуйста, введите корректный email адрес.', 'error');
            return;
        }

        if (isNetlify) {
            // Для Netlify Forms используем стандартную отправку формы
            // Показываем статус загрузки
            showFormStatus('Отправка сообщения...', 'loading');
            
            // Сохраняем данные формы для возможного восстановления
            const formDataBackup = {
                name: formData.name,
                email: formData.email,
                message: formData.message
            };
            
            // Устанавливаем action на текущую страницу с параметром
            contactForm.action = window.location.pathname;
            
            // Не блокируем стандартную отправку - пусть Netlify обработает форму
            // После отправки Netlify вернет на ту же страницу, и мы обработаем результат
        } else {
            // Для локального сервера - блокируем стандартную отправку и используем AJAX
            e.preventDefault();
            showFormStatus('Отправка сообщения...', 'loading');
            
            try {
                const response = await fetch('/api/contact', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json'
                    },
                    body: JSON.stringify(formData)
                });

                const data = await response.json();

                if (response.ok && data.success) {
                    showFormStatus('Спасибо! Ваше сообщение отправлено Хрустяшечке Вкусняшечке! 🐱', 'success');
                    contactForm.reset();
                } else {
                    const errorMessage = data.error || 'Ошибка при отправке. Попробуйте еще раз.';
                    showFormStatus(errorMessage, 'error');
                }
            } catch (error) {
                console.error('Ошибка отправки формы:', error);
                showFormStatus('Произошла ошибка при отправке. Проверьте, что сервер запущен.', 'error');
            }
        }
    });
    
    // Для Netlify: проверяем результат отправки формы при загрузке страницы
    if (isNetlify) {
        // Проверяем параметр success в URL
        const urlParams = new URLSearchParams(window.location.search);
        if (urlParams.get('success') === 'true' || urlParams.has('success')) {
            showFormStatus('Спасибо! Ваше сообщение отправлено Хрустяшечке Вкусняшечке! 🐱', 'success');
            window.history.replaceState({}, document.title, window.location.pathname);
            contactForm.reset();
        }
        
        // Проверяем hash
        if (window.location.hash === '#success') {
            showFormStatus('Спасибо! Ваше сообщение отправлено Хрустяшечке Вкусняшечке! 🐱', 'success');
            window.history.replaceState({}, document.title, window.location.pathname);
            contactForm.reset();
        }
        
        // Проверяем стандартное сообщение Netlify в DOM
        const netlifySuccessMessage = document.querySelector('.netlify-form-success, [data-netlify-success], .form-success');
        if (netlifySuccessMessage) {
            showFormStatus('Спасибо! Ваше сообщение отправлено Хрустяшечке Вкусняшечке! 🐱', 'success');
            contactForm.reset();
            netlifySuccessMessage.style.display = 'none';
        }
        
        // Также проверяем, есть ли скрытое поле с результатом (Netlify может добавить)
        const hiddenSuccess = document.querySelector('input[name="form-success"], input[value*="success"]');
        if (hiddenSuccess && hiddenSuccess.value.includes('success')) {
            showFormStatus('Спасибо! Ваше сообщение отправлено Хрустяшечке Вкусняшечке! 🐱', 'success');
            contactForm.reset();
        }
    }
}

function showFormStatus(message, type) {
    if (!formStatus) return;
    
    formStatus.style.display = 'block';
    formStatus.textContent = message;
    formStatus.className = '';
    
    if (type === 'success') {
        formStatus.style.color = '#10b981';
        formStatus.style.fontWeight = '600';
    } else if (type === 'error') {
        formStatus.style.color = '#ef4444';
        formStatus.style.fontWeight = '600';
    } else if (type === 'loading') {
        formStatus.style.color = '#f97316';
        formStatus.style.fontWeight = '500';
    }
    
    // Автоматически скрыть через 5 секунд для успешных сообщений
    if (type === 'success') {
        setTimeout(() => {
            formStatus.style.display = 'none';
        }, 5000);
    }
}

// Анимация появления элементов при прокрутке (оптимизировано)
const observerOptions = {
    threshold: isMobile ? 0.05 : 0.1, // Меньший threshold на мобильных
    rootMargin: isMobile ? '0px' : '0px 0px -50px 0px' // Убираем margin на мобильных
};

const observer = new IntersectionObserver(function(entries) {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            // На мобильных сразу показываем без анимации
            if (isMobile) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'none';
            } else {
                entry.target.style.opacity = '1';
                // Восстанавливаем оригинальное transform в зависимости от типа элемента
                if (entry.target.classList.contains('benefit-item')) {
                    entry.target.style.transform = 'scale(1)';
                } else if (entry.target.classList.contains('tool-item')) {
                    entry.target.style.transform = 'translateX(0)';
                } else {
                    entry.target.style.transform = 'translateY(0)';
                }
            }
            // Отключаем наблюдение после анимации для оптимизации
            observer.unobserve(entry.target);
        }
    });
}, observerOptions);

// Применяем анимацию к элементам при прокрутке
document.addEventListener('DOMContentLoaded', () => {
    // Контент-карточки
    const contentCards = document.querySelectorAll('.content-card');
    contentCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(30px)';
        card.style.transition = `opacity 0.6s ease ${index * 0.05}s, transform 0.6s ease ${index * 0.05}s`;
        observer.observe(card);
    });

    // Элементы инструментов
    const toolItems = document.querySelectorAll('.tool-item');
    toolItems.forEach((item, index) => {
        item.style.opacity = '0';
        item.style.transform = 'translateX(-20px)';
        item.style.transition = `opacity 0.6s ease ${index * 0.1}s, transform 0.6s ease ${index * 0.1}s`;
        observer.observe(item);
    });

    // Элементы преимуществ
    const benefitItems = document.querySelectorAll('.benefit-item');
    benefitItems.forEach((item, index) => {
        item.style.opacity = '0';
        item.style.transform = 'scale(0.9)';
        item.style.transition = `opacity 0.6s ease ${index * 0.1}s, transform 0.6s ease ${index * 0.1}s`;
        observer.observe(item);
    });
});

// Оптимизированный эффект параллакса для hero секции (отключен для лучшей производительности)
// Можно включить, если нужен эффект, но это может влиять на производительность
/*
const handleParallax = throttle(() => {
    const scrolled = window.pageYOffset;
    const hero = document.querySelector('.hero');
    if (hero && scrolled < window.innerHeight) {
        hero.style.transform = `translateY(${scrolled * 0.3}px)`;
    }
}, 16);

window.addEventListener('scroll', handleParallax, { passive: true });
*/

