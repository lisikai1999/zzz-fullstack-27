<template>
  <div class="dashboard">
    <h1 class="dashboard-title">舆情监测平台</h1>
    <div class="dashboard-grid">
      <div class="card">
        <div class="card-title">情感分布</div>
        <SentimentPie :data="sentimentDistribution" />
      </div>
      <div class="card">
        <div class="card-title">情感趋势</div>
        <TrendLine :data="sentimentTrend" />
      </div>
      <div class="card">
        <div class="card-title">负面预警</div>
        <AlertList :data="alerts" />
      </div>
      <div class="card">
        <div class="card-title">话题热度排行</div>
        <TopicRanking :data="topicRanking" />
      </div>
      <div class="card">
        <div class="card-title">关键词云</div>
        <WordCloud :data="keywords" />
      </div>
      <div class="card">
        <div class="card-title">传播关系图</div>
        <PropagationGraph :data="propagationGraph" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getDashboardOverview } from '../api'
import SentimentPie from '../components/SentimentPie.vue'
import TopicRanking from '../components/TopicRanking.vue'
import TrendLine from '../components/TrendLine.vue'
import WordCloud from '../components/WordCloud.vue'
import AlertList from '../components/AlertList.vue'
import PropagationGraph from '../components/PropagationGraph.vue'

const sentimentDistribution = ref({ positive: 0, neutral: 0, negative: 0 })
const topicRanking = ref([])
const sentimentTrend = ref([])
const keywords = ref([])
const alerts = ref([])
const propagationGraph = ref({ nodes: [], edges: [] })

async function loadData() {
  try {
    const { data } = await getDashboardOverview()
    sentimentDistribution.value = data.sentiment_distribution
    topicRanking.value = data.topic_ranking
    sentimentTrend.value = data.sentiment_trend
    keywords.value = data.keywords
    alerts.value = data.alerts
    propagationGraph.value = data.propagation_graph
  } catch (error) {
    console.error('加载数据失败:', error)
  }
}

onMounted(() => {
  loadData()
  setInterval(loadData, 60000)
})
</script>
