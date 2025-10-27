/**
 * Galerie d'Art Générative et Interactive
 * JavaScript principal
 */

document.addEventListener('DOMContentLoaded', function() {
    console.log('Galerie IA - Application initialisée');
    
    // Animation des éléments au chargement
    animateOnScroll();
    
    // Gestion des messages flash
    autoCloseAlerts();
    
    // Confirmation pour les actions sensibles
    confirmActions();
});

/**
 * Animation des éléments lors du scroll
 */
function animateOnScroll() {
    const elements = document.querySelectorAll('.card, .artwork-card');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
            }
        });
    }, {
        threshold: 0.1
    });
    
    elements.forEach(element => {
        observer.observe(element);
    });
}

/**
 * Fermeture automatique des messages d'alerte après 5 secondes
 */
function autoCloseAlerts() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

/**
 * Confirmation pour les actions de suppression
 */
function confirmActions() {
    const deleteButtons = document.querySelectorAll('[data-confirm]');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm') || 'Êtes-vous sûr ?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
}

/**
 * Fonction utilitaire pour les requêtes AJAX
 */
async function fetchAPI(url, options = {}) {
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
                ...options.headers
            }
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('Erreur API:', error);
        throw error;
    }
}

/**
 * Récupérer le token CSRF pour les requêtes AJAX
 */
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

/**
 * Afficher un spinner de chargement
 */
function showLoader(element) {
    element.innerHTML = '<div class="spinner mx-auto"></div>';
}

/**
 * Masquer le spinner de chargement
 */
function hideLoader(element, content) {
    element.innerHTML = content;
}

/**
 * Afficher une notification toast
 */
function showToast(message, type = 'info') {
    const toastHTML = `
        <div class="toast align-items-center text-white bg-${type} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    const toastContainer = document.querySelector('.toast-container') || createToastContainer();
    toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    
    const toastElement = toastContainer.lastElementChild;
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}

/**
 * Créer un conteneur pour les toasts s'il n'existe pas
 */
function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    document.body.appendChild(container);
    return container;
}

// Export des fonctions pour utilisation dans d'autres fichiers
window.GalerieIA = {
    fetchAPI,
    showLoader,
    hideLoader,
    showToast,
    getCookie
};
