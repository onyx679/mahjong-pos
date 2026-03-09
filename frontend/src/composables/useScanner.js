import { onMounted, onUnmounted, ref } from 'vue'

export function useScanner(onScan) {
    const buffer = ref('')
    const lastKeyTime = ref(0)
    const SCAN_INTERVAL = 100 // 毫秒，扫码枪输入间隔通常极短（放宽到100ms兼容更多型号）

    const handleKeyDown = (e) => {
        // 扫码枪通常以 Enter 结尾
        if (e.key === 'Enter') {
            if (buffer.value.length >= 5) {
                onScan(buffer.value)
            }
            buffer.value = ''
            return
        }

        const now = Date.now()
        // 如果两次按键间隔过长，说明是手动输入而非扫码枪，清空缓冲区重新开始
        if (now - lastKeyTime.value > SCAN_INTERVAL) {
            buffer.value = ''
        }

        // 只记录可见字符
        if (e.key.length === 1) {
            buffer.value += e.key
        }

        lastKeyTime.value = now
    }

    onMounted(() => {
        window.addEventListener('keydown', handleKeyDown)
    })

    onUnmounted(() => {
        window.removeEventListener('keydown', handleKeyDown)
    })

    return {
        buffer
    }
}
