<template>
  <div ref="chartRef" class="card-content"></div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: {
    type: Object,
    default: () => ({ nodes: [], edges: [] })
  }
})

const chartRef = ref(null)
let chart = null

const categories = [
  { name: '正面', itemStyle: { color: '#3fb950' } },
  { name: '中性', itemStyle: { color: '#8b949e' } },
  { name: '负面', itemStyle: { color: '#f85149' } },
]

function renderChart() {
  if (!chart) return
  const { nodes, edges } = props.data
  if (!nodes.length) return

  chart.setOption({
    tooltip: {
      formatter: (params) => {
        if (params.dataType === 'node') {
          return `${params.data.name}<br/>传播度: ${params.data.value}`
        }
        return ''
      }
    },
    legend: {
      data: categories.map(c => c.name),
      textStyle: { color: '#8b949e' },
      top: 0
    },
    series: [{
      type: 'graph',
      layout: 'force',
      data: nodes.map(n => ({
        id: String(n.id),
        name: n.name,
        symbolSize: n.symbolSize,
        category: n.category,
        value: n.value,
      })),
      links: edges.map(e => ({
        source: String(e.source),
        target: String(e.target),
      })),
      categories,
      roam: true,
      draggable: true,
      force: {
        repulsion: 120,
        edgeLength: [60, 150],
        gravity: 0.1
      },
      lineStyle: { color: '#30363d', curveness: 0.2, opacity: 0.6 },
      edgeSymbol: ['none', 'arrow'],
      edgeSymbolSize: 6,
      label: { show: false },
      emphasis: {
        focus: 'adjacency',
        label: { show: true, color: '#e6edf3' }
      }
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
