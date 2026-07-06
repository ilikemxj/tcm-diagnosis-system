/**
 * 中医辨证系统 - 主JavaScript文件
 */

// API基础配置
window.TCM_CONFIG = {
    API_BASE_URL: window.location.origin,
    UPLOAD_MAX_SIZE: 16 * 1024 * 1024, // 16MB
    ALLOWED_IMAGE_TYPES: ['image/jpeg', 'image/png', 'image/gif', 'image/bmp']
};

// 工具函数
const TCM_UTILS = {
    /**
     * 格式化日期
     * @param {string|Date} date - 日期字符串或Date对象
     * @param {string} format - 格式，默认'YYYY-MM-DD HH:mm:ss'
     * @returns {string} 格式化后的日期
     */
    formatDate(date, format = 'YYYY-MM-DD HH:mm:ss') {
        if (!date) return '';
        
        const d = new Date(date);
        if (isNaN(d.getTime())) return '';
        
        const pad = (n) => n.toString().padStart(2, '0');
        
        const replacements = {
            'YYYY': d.getFullYear(),
            'MM': pad(d.getMonth() + 1),
            'DD': pad(d.getDate()),
            'HH': pad(d.getHours()),
            'mm': pad(d.getMinutes()),
            'ss': pad(d.getSeconds())
        };
        
        return format.replace(/YYYY|MM|DD|HH|mm|ss/g, match => replacements[match]);
    },

    /**
     * 格式化文件大小
     * @param {number} bytes - 字节数
     * @returns {string} 格式化后的大小
     */
    formatFileSize(bytes) {
        if (bytes === 0) return '0 B';
        
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },

    /**
     * 验证手机号
     * @param {string} phone - 手机号
     * @returns {boolean} 是否有效
     */
    validatePhone(phone) {
        return /^1[3-9]\d{9}$/.test(phone);
    },

    /**
     * 验证邮箱
     * @param {string} email - 邮箱地址
     * @returns {boolean} 是否有效
     */
    validateEmail(email) {
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    },

    /**
     * 深拷贝对象
     * @param {Object} obj - 要拷贝的对象
     * @returns {Object} 拷贝后的对象
     */
    deepClone(obj) {
        return JSON.parse(JSON.stringify(obj));
    },

    /**
     * 显示加载动画
     * @param {string} message - 加载信息
     */
    showLoading(message = '加载中...') {
        let overlay = document.getElementById('loading-overlay');
        
        if (!overlay) {
            overlay = document.createElement('div');
            overlay.id = 'loading-overlay';
            overlay.className = 'loading-overlay';
            overlay.innerHTML = `
                <div class="loading-spinner"></div>
                <div class="mt-3">${message}</div>
            `;
            document.body.appendChild(overlay);
        } else {
            overlay.style.display = 'flex';
        }
    },

    /**
     * 隐藏加载动画
     */
    hideLoading() {
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            overlay.style.display = 'none';
        }
    },

    /**
     * 显示消息提示
     * @param {string} message - 消息内容
     * @param {string} type - 类型：success, error, warning, info
     * @param {number} duration - 显示时长(毫秒)
     */
    showMessage(message, type = 'info', duration = 3000) {
        // 使用Element UI的消息提示
        if (window.Vue && Vue.prototype.$message) {
            Vue.prototype.$message({
                message,
                type,
                duration
            });
        } else {
            // 备用方案：使用原生alert
            alert(`${type.toUpperCase()}: ${message}`);
        }
    },

    /**
     * 防抖函数
     * @param {Function} func - 要执行的函数
     * @param {number} wait - 等待时间(毫秒)
     * @returns {Function} 防抖后的函数
     */
    debounce(func, wait = 300) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    /**
     * 节流函数
     * @param {Function} func - 要执行的函数
     * @param {number} limit - 限制时间(毫秒)
     * @returns {Function} 节流后的函数
     */
    throttle(func, limit = 300) {
        let inThrottle;
        return function(...args) {
            if (!inThrottle) {
                func.apply(this, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
};

// API请求封装
class TCM_API {
    constructor(baseUrl = TCM_CONFIG.API_BASE_URL) {
        this.baseUrl = baseUrl;
    }

    /**
     * 发起API请求
     * @param {string} endpoint - API端点
     * @param {string} method - HTTP方法
     * @param {Object} data - 请求数据
     * @returns {Promise} Promise对象
     */
    async request(endpoint, method = 'GET', data = null) {
        const url = `${this.baseUrl}${endpoint}`;
        const options = {
            method: method.toUpperCase(),
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            credentials: 'include' // 包含cookie
        };

        if (data && (method === 'POST' || method === 'PUT')) {
            options.body = JSON.stringify(data);
        }

        try {
            TCM_UTILS.showLoading('请求中...');
            
            const response = await fetch(url, options);
            const result = await response.json();
            
            TCM_UTILS.hideLoading();
            
            if (!result.success) {
                TCM_UTILS.showMessage(result.message || '请求失败', 'error');
                throw new Error(result.message || 'API请求失败');
            }
            
            return result;
        } catch (error) {
            TCM_UTILS.hideLoading();
            console.error('API请求错误:', error);
            
            if (error.name === 'TypeError' && error.message.includes('fetch')) {
                TCM_UTILS.showMessage('网络连接失败，请检查服务器状态', 'error');
            } else {
                TCM_UTILS.showMessage(error.message || '请求失败', 'error');
            }
            
            throw error;
        }
    }

    /**
     * 上传文件
     * @param {string} endpoint - API端点
     * @param {File} file - 要上传的文件
     * @param {Object} formData - 附加表单数据
     * @returns {Promise} Promise对象
     */
    async uploadFile(endpoint, file, formData = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const data = new FormData();
        
        data.append('file', file);
        
        // 添加附加数据
        Object.keys(formData).forEach(key => {
            data.append(key, formData[key]);
        });

        try {
            TCM_UTILS.showLoading('上传中...');
            
            const response = await fetch(url, {
                method: 'POST',
                body: data,
                credentials: 'include'
            });
            
            const result = await response.json();
            
            TCM_UTILS.hideLoading();
            
            if (!result.success) {
                TCM_UTILS.showMessage(result.message || '上传失败', 'error');
                throw new Error(result.message || '文件上传失败');
            }
            
            TCM_UTILS.showMessage('上传成功', 'success');
            return result;
        } catch (error) {
            TCM_UTILS.hideLoading();
            console.error('文件上传错误:', error);
            throw error;
        }
    }

    // 患者相关API
    patient = {
        create: (data) => this.request('/api/patient/create', 'POST', data),
        list: (params = {}) => {
            const query = new URLSearchParams(params).toString();
            return this.request(`/api/patient/list${query ? '?' + query : ''}`);
        },
        get: (id) => this.request(`/api/patient/${id}`),
        update: (id, data) => this.request(`/api/patient/${id}/update`, 'PUT', data),
        records: (id) => this.request(`/api/patient/${id}/medical_records`)
    };

    // 诊断相关API
    diagnosis = {
        createRecord: (data) => this.request('/api/diagnosis/create_medical_record', 'POST', data),
        perform: (data) => this.request('/api/diagnosis/perform_diagnosis', 'POST', data),
        getResult: (recordId) => this.request(`/api/diagnosis/get_diagnosis_result/${recordId}`),
        syndromes: () => this.request('/api/diagnosis/syndrome_types'),
        symptoms: () => this.request('/api/diagnosis/symptoms'),
        statistics: () => this.request('/api/diagnosis/statistics')
    };

    // 图像相关API
    image = {
        upload: (file, type = 'tongue') => this.uploadFile('/api/image/upload', file, { type }),
        analyze: (data) => this.request('/api/image/analyze', 'POST', data),
        features: (data) => this.request('/api/image/features', 'POST', data),
        list: () => this.request('/api/image/list')
    };

    // 认证相关API
    auth = {
        login: (data) => this.request('/api/auth/login', 'POST', data),
        logout: () => this.request('/api/auth/logout', 'POST'),
        currentUser: () => this.request('/api/auth/current_user')
    };
}

// 图像处理工具
class ImageProcessor {
    /**
     * 压缩图片
     * @param {File} file - 图片文件
     * @param {number} maxWidth - 最大宽度
     * @param {number} maxHeight - 最大高度
     * @param {number} quality - 质量(0-1)
     * @returns {Promise<File>} 压缩后的文件
     */
    static async compressImage(file, maxWidth = 800, maxHeight = 800, quality = 0.8) {
        return new Promise((resolve, reject) => {
            if (!file.type.startsWith('image/')) {
                reject(new Error('文件不是图片'));
                return;
            }

            const reader = new FileReader();
            reader.readAsDataURL(file);
            
            reader.onload = (e) => {
                const img = new Image();
                img.src = e.target.result;
                
                img.onload = () => {
                    const canvas = document.createElement('canvas');
                    let width = img.width;
                    let height = img.height;
                    
                    // 计算缩放比例
                    if (width > height) {
                        if (width > maxWidth) {
                            height *= maxWidth / width;
                            width = maxWidth;
                        }
                    } else {
                        if (height > maxHeight) {
                            width *= maxHeight / height;
                            height = maxHeight;
                        }
                    }
                    
                    canvas.width = width;
                    canvas.height = height;
                    
                    const ctx = canvas.getContext('2d');
                    ctx.drawImage(img, 0, 0, width, height);
                    
                    // 转换为Blob
                    canvas.toBlob(
                        (blob) => {
                            if (!blob) {
                                reject(new Error('图片压缩失败'));
                                return;
                            }
                            
                            // 创建新的File对象
                            const compressedFile = new File(
                                [blob],
                                file.name,
                                { type: file.type, lastModified: Date.now() }
                            );
                            
                            resolve(compressedFile);
                        },
                        file.type,
                        quality
                    );
                };
                
                img.onerror = () => {
                    reject(new Error('图片加载失败'));
                };
            };
            
            reader.onerror = () => {
                reject(new Error('文件读取失败'));
            };
        });
    }

    /**
     * 获取图片基本信息
     * @param {File} file - 图片文件
     * @returns {Promise<Object>} 图片信息
     */
    static async getImageInfo(file) {
        return new Promise((resolve, reject) => {
            if (!file.type.startsWith('image/')) {
                reject(new Error('文件不是图片'));
                return;
            }

            const reader = new FileReader();
            reader.readAsDataURL(file);
            
            reader.onload = (e) => {
                const img = new Image();
                img.src = e.target.result;
                
                img.onload = () => {
                    resolve({
                        width: img.width,
                        height: img.height,
                        size: file.size,
                        type: file.type,
                        name: file.name,
                        dataUrl: e.target.result
                    });
                };
                
                img.onerror = () => {
                    reject(new Error('图片加载失败'));
                };
            };
            
            reader.onerror = () => {
                reject(new Error('文件读取失败'));
            };
        });
    }

    /**
     * 验证图片文件
     * @param {File} file - 图片文件
     * @returns {Object} 验证结果
     */
    static validateImageFile(file) {
        const maxSize = TCM_CONFIG.UPLOAD_MAX_SIZE;
        const allowedTypes = TCM_CONFIG.ALLOWED_IMAGE_TYPES;
        
        if (!file) {
            return { valid: false, message: '请选择文件' };
        }
        
        if (!allowedTypes.includes(file.type)) {
            return { 
                valid: false, 
                message: `不支持的文件类型，请上传${allowedTypes.map(t => t.split('/')[1].toUpperCase()).join(', ')}格式的图片` 
            };
        }
        
        if (file.size > maxSize) {
            return { 
                valid: false, 
                message: `文件大小不能超过${TCM_UTILS.formatFileSize(maxSize)}` 
            };
        }
        
        return { valid: true, message: '文件验证通过' };
    }
}

// 数据存储管理
class DataStore {
    constructor() {
        this.store = {
            patients: [],
            syndromes: [],
            symptoms: [],
            currentPatient: null,
            currentDiagnosis: null,
            statistics: {}
        };
    }

    /**
     * 设置数据
     * @param {string} key - 键名
     * @param {any} value - 值
     */
    set(key, value) {
        this.store[key] = value;
        this.saveToLocalStorage();
    }

    /**
     * 获取数据
     * @param {string} key - 键名
     * @returns {any} 值
     */
    get(key) {
        return this.store[key];
    }

    /**
     * 清除所有数据
     */
    clear() {
        this.store = {
            patients: [],
            syndromes: [],
            symptoms: [],
            currentPatient: null,
            currentDiagnosis: null,
            statistics: {}
        };
        localStorage.removeItem('tcm_data_store');
    }

    /**
     * 保存到本地存储
     */
    saveToLocalStorage() {
        try {
            localStorage.setItem('tcm_data_store', JSON.stringify(this.store));
        } catch (error) {
            console.warn('本地存储失败:', error);
        }
    }

    /**
     * 从本地存储加载
     */
    loadFromLocalStorage() {
        try {
            const saved = localStorage.getItem('tcm_data_store');
            if (saved) {
                this.store = JSON.parse(saved);
            }
        } catch (error) {
            console.warn('本地存储加载失败:', error);
            this.clear();
        }
    }
}

// 全局变量
window.TCM_API = new TCM_API();
window.TCM_UTILS = TCM_UTILS;
window.ImageProcessor = ImageProcessor;
window.DataStore = DataStore;

// 页面加载完成后的初始化
document.addEventListener('DOMContentLoaded', function() {
    console.log('中医辨证系统 - JavaScript已加载');
    
    // 初始化数据存储
    const dataStore = new DataStore();
    dataStore.loadFromLocalStorage();
    
    // 设置全局错误处理
    window.addEventListener('error', function(event) {
        console.error('全局错误:', event.error);
        TCM_UTILS.showMessage('系统发生错误，请刷新页面重试', 'error');
    });
    
    // 检查API连接状态
    checkAPIConnection();
    
    // 初始化工具提示
    initTooltips();
});

/**
 * 检查API连接状态
 */
async function checkAPIConnection() {
    try {
        await window.TCM_API.auth.currentUser();
        updateConnectionStatus(true);
    } catch (error) {
        updateConnectionStatus(false);
    }
}

/**
 * 更新连接状态显示
 * @param {boolean} connected - 是否连接成功
 */
function updateConnectionStatus(connected) {
    const indicator = document.querySelector('.tcm-status-indicator');
    if (indicator) {
        if (connected) {
            indicator.className = 'tcm-status-indicator status-success';
            indicator.innerHTML = '<i class="fas fa-circle me-2"></i>系统运行正常';
        } else {
            indicator.className = 'tcm-status-indicator status-error';
            indicator.innerHTML = '<i class="fas fa-circle me-2"></i>API连接异常';
        }
    }
}

/**
 * 初始化工具提示
 */
function initTooltips() {
    // 使用Element UI的工具提示
    if (window.Vue && Vue.prototype.$tooltip) {
        // Element UI会自动处理
    } else {
        // 备用方案：使用title属性
        const elements = document.querySelectorAll('[data-tooltip]');
        elements.forEach(el => {
            el.title = el.dataset.tooltip;
        });
    }
}

/**
 * 导出诊断结果
 * @param {Object} diagnosisResult - 诊断结果数据
 */
function exportDiagnosisResult(diagnosisResult) {
    if (!diagnosisResult) {
        TCM_UTILS.showMessage('没有可导出的数据', 'warning');
        return;
    }

    try {
        const data = {
            export_time: new Date().toISOString(),
            system_info: {
                system_name: '中医多模态辨证辅助诊疗系统',
                version: '1.0',
                export_format: 'JSON'
            },
            diagnosis_data: diagnosisResult
        };

        const jsonStr = JSON.stringify(data, null, 2);
        const blob = new Blob([jsonStr], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        
        a.href = url;
        a.download = `辨证结果_${TCM_UTILS.formatDate(new Date(), 'YYYYMMDD_HHmmss')}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        TCM_UTILS.showMessage('导出成功', 'success');
    } catch (error) {
        console.error('导出失败:', error);
        TCM_UTILS.showMessage('导出失败', 'error');
    }
}

/**
 * 打印诊断结果
 * @param {Object} diagnosisResult - 诊断结果数据
 */
function printDiagnosisResult(diagnosisResult) {
    if (!diagnosisResult) {
        TCM_UTILS.showMessage('没有可打印的数据', 'warning');
        return;
    }

    const printWindow = window.open('', '_blank');
    if (!printWindow) {
        TCM_UTILS.showMessage('弹出窗口被阻止，请允许弹出窗口', 'warning');
        return;
    }

    const content = `
        <!DOCTYPE html>
        <html>
        <head>
            <title>中医辨证结果报告</title>
            <style>
                body { font-family: "Microsoft YaHei", sans-serif; padding: 20px; }
                .header { text-align: center; margin-bottom: 30px; border-bottom: 2px solid #2c7c6c; padding-bottom: 10px; }
                .section { margin-bottom: 20px; }
                .section-title { color: #2c7c6c; font-weight: bold; border-left: 4px solid #2c7c6c; padding-left: 10px; margin: 15px 0 10px 0; }
                .syndrome-tag { background-color: #2c7c6c; color: white; padding: 5px 10px; border-radius: 15px; margin: 5px; display: inline-block; }
                .symptom-tag { background-color: #f5f1e8; padding: 3px 8px; border-radius: 12px; margin: 3px; display: inline-block; border: 1px solid #ddd; }
                .print-time { text-align: right; color: #666; font-size: 12px; margin-top: 30px; }
                @media print {
                    body { padding: 0; }
                    .no-print { display: none; }
                }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>中医辨证结果报告</h1>
                <p>中医多模态辨证辅助诊疗系统</p>
            </div>
            
            <div class="section">
                <div class="section-title">基本信息</div>
                <p><strong>诊断时间：</strong>${diagnosisResult.system_diagnosis?.diagnosis_time || '未知'}</p>
                <p><strong>置信度：</strong>${diagnosisResult.system_diagnosis?.confidence_score ? (diagnosisResult.system_diagnosis.confidence_score * 100).toFixed(1) + '%' : '未知'}</p>
                <p><strong>融合方法：</strong>${diagnosisResult.system_diagnosis?.fusion_method || '未知'}</p>
            </div>
            
            <div class="section">
                <div class="section-title">辨证结果</div>
                ${diagnosisResult.syndrome_results?.map(result => `
                    <div style="margin-bottom: 10px;">
                        <strong>${result.syndrome_name}</strong> (${(result.confidence * 100).toFixed(0)}%)
                        ${result.treatment_principle ? `<p><em>治则建议：${result.treatment_principle}</em></p>` : ''}
                    </div>
                `).join('') || '<p>无辨证结果</p>'}
            </div>
            
            <div class="section">
                <div class="section-title">支持证据</div>
                ${diagnosisResult.syndrome_results?.[0]?.supporting_evidence ? `
                    <p>${JSON.stringify(diagnosisResult.syndrome_results[0].supporting_evidence)}</p>
                ` : '<p>无详细证据数据</p>'}
            </div>
            
            <div class="print-time">
                打印时间：${TCM_UTILS.formatDate(new Date())}
            </div>
            
            <div class="no-print" style="margin-top: 20px; text-align: center;">
                <button onclick="window.print()" style="padding: 10px 20px; background-color: #2c7c6c; color: white; border: none; border-radius: 5px; cursor: pointer;">
                    打印报告
                </button>
                <button onclick="window.close()" style="padding: 10px 20px; margin-left: 10px; background-color: #6c757d; color: white; border: none; border-radius: 5px; cursor: pointer;">
                    关闭窗口
                </button>
            </div>
        </body>
        </html>
    `;

    printWindow.document.write(content);
    printWindow.document.close();
}