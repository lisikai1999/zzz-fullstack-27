<template>
  <div ref="chartRef" class="card-content"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Array, default: () => [] }
})

const chartRef = ref(null)
let chart = null

function renderChart() {
  if (!chart || !props.data.length) return
  const times = props.data.map(d => d.time)
  const posAvg = props.data.map(d => d.positive_avg)
  const negAvg = props.data.map(d => Math.abs(d.negative_avg))
  const counts = props.data.map(d => d.count)

  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: {
      data: ['正面均值', '负面均值', '提及量'],
      textStyle: { color: '#8b949e' },
      top: 0
    },
    grid: { left: '3%', right: '4%', bottom: '10%', top: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: times,
      axisLabel: { color: '#8b949e', fontSize: 10, rotate: 30 },
      axisLine: { lineStyle: { color: '#30363d' } }
    },
    yAxis: [
      {
        type: 'value',
        name: '情感得分',
        nameTextStyle: { color: '#8b949e' },
        axisLabel: { color: '#8b949e' },
        splitLine: { lineStyle: { color: '#21262d' } }
      },
      {
        type: 'value',
        name: '提及量',
        nameTextStyle: { color: '#8b949e' },
        axisLabel: { color: '#8b949e' },
        splitLine: { show: false }
      }
    ],
    series: [
      {
        name: '正面均值',
        type: 'line',
        data: posAvg,
        smooth: true,
        lineStyle: { color: '#3fb950', width: 2 },
        itemStyle: { color: '#3fb950' },
        areaStyle: { color: 'rgba(63, 185, 80, 0.1)' }
      },
      {
        name: '负面均值',
        type: 'line',
        data: negAvg,
        smooth: true,
        lineStyle: { color: '#f85149', width: 2 },
        itemStyle: { color: '#f85149' },
        areaStyle: { color: 'rgba(248, 81, 73, 0.1)' }
      },
      {
        name: '提及量',
        type: 'bar',
        yAxisIndex: 1,
        data: counts,
        itemStyle: { color: 'rgba(88, 166, 255, 0.3)' },
        barWidth: '40%'
      }
    ]
  })
}

onMounted(() => {
  chart = echarts.init(chartRef.value)
  renderChart()
  window.addEventListener('resize', () => chart?.resize())
})

watch(() => props.data, renderChart, { deep: true })
</script>
