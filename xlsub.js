// 1. 必须定义全局的 WidgetMetadata 对象
var WidgetMetadata = {
    id: "xunlei_subtitle",        // 组件唯一ID
    title: "迅雷字幕",             // 组件显示名称
    description: "通过迅雷API搜索字幕",
    version: "1.0.0",
    modules: [{
        id: "search_subtitle",
        title: "搜索字幕",
        type: "media_list",       // 模块类型，默认为 media_list
        functionName: "searchSubtitle",  // 必须指向一个全局函数
        params: [{
            name: "keyword",
            label: "关键词",
            type: "input",        // 参数类型，例如 input 表示文本输入
            required: true
        }]
    }]
};

// 2. 实现 functionName 指向的全局函数
// 该函数接收参数对象，并必须返回一个数组
async function searchSubtitle(params) {
    var keyword = params.keyword;
    if (!keyword) {
        return []; // 空结果必须返回空数组 []
    }

    // 使用组件系统内置的 Widget.http API 发起网络请求
    // 这是规范提供的网络请求工具，比直接使用 fetch 更安全可靠
    var apiUrl = "https://api-shoulei-ssl.xunlei.com/oracle/subtitle";
    var response = await Widget.http.get(apiUrl, {
        params: { name: keyword }
    });

    if (!response.ok) {
        throw new Error("请求失败: " + response.status);
    }

    // 解析返回的数据 (假设返回结构包含 data 数组)
    var result = response.data;
    var items = Array.isArray(result) ? result : (result.data || result.subs || []);

    // 将迅雷API的返回格式，映射为 biecuile 组件规范要求的格式
    // 返回的每个对象至少需要包含 id 和 title，通常还需要 videoUrl 或 link
    return items.map(function(item, index) {
        return {
            id: String(item.id || item.url || ("sub_" + index)), // id 必须为字符串且在列表内唯一
            title: item.name || item.title || "未命名字幕",
            // 对于字幕组件，可以将下载链接放在 link 或 videoUrl 字段中
            // 具体使用哪个字段取决于 biecuile 如何消费字幕组件的返回结果
            link: item.url || item.download_url || "",
            // 可选：添加其他辅助信息
            description: item.extraName || "",
            score: item.score || 0
        };
    });
}
