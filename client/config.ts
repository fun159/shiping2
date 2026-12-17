// 根目录的 config.ts
// 注意：这个文件不参与构建，所以我们需要在代码中动态加载

// 定义配置类型
interface AppConfig {
    apiBaseURL: string;
}

// 根据当前环境变量或者逻辑设置配置
const config: AppConfig = {
    apiBaseURL: window.location.protocol + "//" + window.location.hostname + ":10095/api"
};

export default config;