document.addEventListener('DOMContentLoaded', () => {
    let allData = [];
    let activeSubject = 'all';
    
    const subjectMap = {
        'OS/OPERATING SYSTEM': { name: 'Operating System', color: '#38BDF8', rgb: '56,189,248', icon: 'ti-cpu' },
        'OOP/JAVA': { name: 'Object Oriented Programming', color: '#F59E0B', rgb: '245,158,11', icon: 'ti-coffee' },
        'COA/COMPUTER ORGANIZATION/ARCHITECTURE': { name: 'Computer Organization & Architecture', color: '#10B981', rgb: '16,185,129', icon: 'ti-server' },
        'ADA/DAA/ALGORITHM': { name: 'Design & Analysis of Algorithms', color: '#8B5CF6', rgb: '139,92,246', icon: 'ti-git-merge' },
        'DBMS/DATABASE': { name: 'Database Management', color: '#EC4899', rgb: '236,72,153', icon: 'ti-database' },
        'DM/DISCRETE/MATHS/MATHEMATICS': { name: 'Discrete Mathematics', color: '#F43F5E', rgb: '244,63,94', icon: 'ti-math-function' },
        'PEM/ECONOMICS/MANAGEMENT': { name: 'Principles of Economics', color: '#EAB308', rgb: '234,179,8', icon: 'ti-chart-bar' }
    };

    const DOM = {
        grid: document.getElementById('materialsGrid'),
        subjectFilters: document.getElementById('subjectFilters'),
        qualityFilters: document.querySelectorAll('.quality-checkbox'),
        searchInput: document.getElementById('searchInput'),
        resultCount: document.getElementById('resultCount'),
        viewTitle: document.getElementById('viewTitle')
    };

    // Initialize
    async function init() {
        try {
            const response = await fetch('./data.json');
            if (!response.ok) throw new Error('Failed to load data');
            allData = await response.json();
            
            // Clean up titles and subjects for better display
            allData = allData.map(item => {
                let sName = (item.subject && item.subject !== 'UNKNOWN') ? item.subject : resolveSubject(item);
                let title = item.title || 'Material';
                
                const lowerTitle = title.toLowerCase();
                const isGeneric = lowerTitle.includes('download') || lowerTitle.includes('downlaod') || lowerTitle.includes('click here') || lowerTitle.includes('access material');
                
                return {
                    ...item,
                    displaySubject: sName,
                    displayTitle: isGeneric ? `${sName} Material` : title
                };
            });

            renderFilters();
            renderGrid();
            attachEvents();
        } catch (error) {
            console.error('Error loading data:', error);
            DOM.grid.innerHTML = `
                <div class="empty-state">
                    <i class="ti ti-alert-circle"></i>
                    <h3>Failed to load materials</h3>
                    <p>${error.message || 'Please check if data.json is available.'}</p>
                </div>
            `;
        }
    }

    function resolveSubject(item) {
        const urlStr = (item.page_url || '').toLowerCase();
        
        // Guess subject from page_url if it's UNKNOWN
        if (urlStr.includes('os-') || urlStr.includes('operating-system')) return 'Operating System';
        if (urlStr.includes('dbms') || urlStr.includes('database-management')) return 'Database Management';
        if (urlStr.includes('oop') || urlStr.includes('object-oriented')) return 'Object Oriented Programming';
        if (urlStr.includes('coa') || urlStr.includes('computer-organization') || urlStr.includes('computer-architecture')) return 'Computer Architecture';
        if (urlStr.includes('pem') || urlStr.includes('principles-of-economics')) return 'Principles of Economics and Management';
        if (urlStr.includes('discrete-mathematics') || urlStr.includes('dm-')) return 'Discrete Mathematics';
        if (urlStr.includes('ada') || urlStr.includes('daa') || urlStr.includes('algorithms')) return 'Design & Analysis of Algorithms';
        if (urlStr.includes('1st-year')) return 'First Year Common';
        
        return 'General Material';
    }

    function getSubjectStyle(subjectStr) {
        const safeStr = subjectStr || '';
        for (const [key, value] of Object.entries(subjectMap)) {
            const keys = key.split('/');
            for (const k of keys) {
                if (safeStr.toUpperCase().includes(k) || safeStr.includes(value.name)) {
                    return value;
                }
            }
        }
        return { name: safeStr, color: '#64748B', rgb: '100,116,139', icon: 'ti-file' };
    }

    function getQualityLabel(score) {
        if (score >= 50) return { label: 'Official', class: 'high' };
        if (score > 0) return { label: 'Community', class: 'medium' };
        return { label: 'Unverified', class: '' };
    }

    function renderFilters() {
        const counts = { 'all': allData.length };
        allData.forEach(item => {
            const style = getSubjectStyle(item.displaySubject);
            counts[style.name] = (counts[style.name] || 0) + 1;
        });

        let html = `
            <li>
                <button class="filter-btn active" data-subject="all">
                    <span class="name">All Subjects</span>
                    <span class="count">${counts['all']}</span>
                </button>
            </li>
        `;

        Object.values(subjectMap).forEach(sub => {
            if (counts[sub.name]) {
                html += `
                    <li>
                        <button class="filter-btn" data-subject="${sub.name}">
                            <span class="name">${sub.name}</span>
                            <span class="count">${counts[sub.name]}</span>
                        </button>
                    </li>
                `;
            }
        });
        
        const otherCount = allData.length - Object.values(subjectMap).reduce((acc, sub) => acc + (counts[sub.name] || 0), 0);
        if(otherCount > 0) {
            html += `
                <li>
                    <button class="filter-btn" data-subject="other">
                        <span class="name">Other / 1st Year</span>
                        <span class="count">${otherCount}</span>
                    </button>
                </li>
            `;
        }

        DOM.subjectFilters.innerHTML = html;
    }

    function highlightText(text, query) {
        if (!query) return text;
        const regex = new RegExp(`(${query})`, 'gi');
        return text.replace(regex, '<mark class="highlight">$1</mark>');
    }

    function renderGrid() {
        try {
            const searchTerm = (DOM.searchInput.value || '').toLowerCase();
            const activeQualities = Array.from(DOM.qualityFilters)
                .filter(cb => cb.checked)
                .map(cb => cb.value);

            const filtered = allData.filter(item => {
                const style = getSubjectStyle(item.displaySubject);
                
                let subjectMatch = false;
                if (activeSubject === 'all') subjectMatch = true;
                else if (activeSubject === 'other') {
                    subjectMatch = !Object.values(subjectMap).some(sub => sub.name === style.name);
                }
                else subjectMatch = style.name === activeSubject;

                const dTitle = item.displayTitle || '';
                const dSubj = item.displaySubject || '';
                const dYear = String(item.year || '');
                
                const searchMatch = dTitle.toLowerCase().includes(searchTerm) || 
                                    dSubj.toLowerCase().includes(searchTerm) ||
                                    dYear.includes(searchTerm);
                                    
                let qualityMatch = false;
                if (item.quality_score >= 50 && activeQualities.includes('high')) qualityMatch = true;
                if (item.quality_score < 50 && activeQualities.includes('medium')) qualityMatch = true;

                return subjectMatch && searchMatch && qualityMatch;
            });

            DOM.resultCount.textContent = `${filtered.length} resources found`;
            
            if (filtered.length === 0) {
                DOM.grid.innerHTML = `
                    <div class="empty-state">
                        <i class="ti ti-search"></i>
                        <h3>No materials found</h3>
                        <p>Try adjusting your filters or search term.</p>
                    </div>
                `;
                return;
            }

            DOM.grid.innerHTML = filtered.map(item => {
                const style = getSubjectStyle(item.displaySubject);
                const qualityLabel = item.quality_score >= 60 ? 'Official' : 'Community';
                const qualityClass = item.quality_score >= 60 ? 'official' : 'community';
                
                let href = item.download_url || '#';
                if(item.format && item.format.includes('com/file/d/')) {
                    href = `https://drive.google.${item.format}`;
                }
                
                return `
                    <article class="resource-card" style="--card-accent: ${style.color}; --card-accent-rgb: ${style.rgb};">
                        <div class="card-header">
                            <div class="subject-tag">
                                <i class="ti ${style.icon}"></i>
                                ${style.name}
                            </div>
                            <span class="type-badge ${qualityClass}">${qualityLabel}</span>
                        </div>
                        <h3 class="card-title" title="${item.displayTitle}">${highlightText(item.displayTitle, searchTerm)}</h3>
                        
                        <div class="card-meta">
                            ${item.year ? `<div class="meta-item"><i class="ti ti-calendar"></i> ${item.season || ''} ${item.year}</div>` : ''}
                            <div class="meta-item"><i class="ti ${item.resource_type === 'question_paper' ? 'ti-file-description' : 'ti-notes'}"></i> ${item.resource_type.replace('_', ' ')}</div>
                        </div>
                        
                        <div class="card-actions">
                            <a href="${href}" target="_blank" rel="noopener noreferrer" class="btn btn-primary">
                                <i class="ti ti-download"></i> Download
                            </a>
                            ${item.page_url ? `
                            <a href="${item.page_url}" target="_blank" rel="noopener noreferrer" class="btn btn-outline" title="Source Page">
                                <i class="ti ti-external-link"></i>
                            </a>` : ''}
                        </div>
                    </article>
                `;
            }).join('');
        } catch(e) {
            console.error("Render error:", e);
            DOM.grid.innerHTML = `<div class="empty-state"><h3>Render Error</h3><p>${e.message}</p></div>`;
        }
    }

    function attachEvents() {
        let debounceTimer;
        DOM.searchInput.addEventListener('input', () => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(renderGrid, 150);
        });
        
        DOM.qualityFilters.forEach(cb => {
            cb.addEventListener('change', renderGrid);
        });

        DOM.subjectFilters.addEventListener('click', (e) => {
            const btn = e.target.closest('.filter-btn');
            if (!btn) return;

            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            activeSubject = btn.dataset.subject;
            DOM.viewTitle.textContent = btn.querySelector('.name').textContent;
            
            renderGrid();
        });
    }

    init();
});
