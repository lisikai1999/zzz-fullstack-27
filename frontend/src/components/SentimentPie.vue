<template>
  <div ref="chartRef" class="card-content"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: {
    type: Object,
    default: () => ({ positive: 0, neutral: 0, negative: 0 })
  }
})

const chartRef = ref(null)
let chart = null

function renderChart() {
  if (!chart) return
  const { positive, neutral, negative } = props.data
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: {
      bottom: '5%',
      textStyle: { color: '#8b949e' }
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 6, borderColor: '#161b22', borderWidth: 2 },
      label: { show: true, color: '#c9d1d9', formatter: '{b}\n{d}%' },
      data: [
        { value: positive, name: '正面', itemStyle: { color: '#3fb950' } },
        { value: neutral, name: '中性', itemStyle: { color: '#8b949e' } },
        { value: negative, name: '负面', itemStyle: { color: '#f85149' } },
      ]
    }]
  })
}

onMounted(() => {
  chart = echarts.init(chartRef.value)
  renderChart()
  window.addEventListener('resize', () => chart?.resize())
})

watch(() => props.data, renderChart, { deep: true })
</script>
