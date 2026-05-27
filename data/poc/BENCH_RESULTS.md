# Prime Radiant PoC — Retrieval Benchmark Results

_Built from `tests/scenarios.yaml` (15 scenarios) × 5 modes × 3 trials (median latency reported)._

## Summary

| mode | median ms | p99 ms | recall@5 | recall@10 |
|---|---:|---:|---:|---:|
| plain | 75.16 | 84.65 | 0.647 | 0.729 |
| vss | 75.95 | 80.81 | 0.647 | 0.729 |
| fts | 11.96 | 23.41 | 0.491 | 0.668 |
| hybrid | 85.29 | 89.68 | 0.677 | 0.798 |
| hybrid+pgq | 87.53 | 95.11 | 0.677 | 0.798 |

## Per-scenario detail

### cross-era-amsterdam-analog
`must_appear_in_top_10`: place:amsterdam-1650, machine:bank-of-amsterdam-1609, machine:amsterdam-bourse-1602

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 77.1 | 1.00 | 1.00 | place:amsterdam-1650, machine:amsterdam-bourse-1602, place:antwerp-1500-1568, machine:bank-of-amsterdam-1609, machine:central-bank-wisselbank-merchant-1609, place:new-york-city-2000, place:london-1900, machine:dutch-republic-1581, machine:world-bank-imf-complex-1944, machine:hanseatic-league-1356 |
| vss | 79.2 | 1.00 | 1.00 | place:amsterdam-1650, machine:amsterdam-bourse-1602, place:antwerp-1500-1568, machine:bank-of-amsterdam-1609, machine:central-bank-wisselbank-merchant-1609, place:new-york-city-2000, place:london-1900, machine:dutch-republic-1581, machine:world-bank-imf-complex-1944, machine:hanseatic-league-1356 |
| fts | 13.4 | 0.67 | 1.00 | place:amsterdam-1650, place:antwerp-1500-1568, machine:bank-of-amsterdam-1609, place:london-1900, machine:central-bank-wisselbank-merchant-1609, machine:amsterdam-bourse-1602, place:new-york-city-2000, machine:dutch-republic-1581, place:digital-network-place-2020, machine:joint-stock-company-mercantile-1602 |
| hybrid | 88.4 | 1.00 | 1.00 | place:amsterdam-1650, place:antwerp-1500-1568, machine:bank-of-amsterdam-1609, machine:amsterdam-bourse-1602, machine:central-bank-wisselbank-merchant-1609, place:london-1900, place:new-york-city-2000, machine:dutch-republic-1581, place:digital-network-place-2020, machine:italian-city-state-banking-medici-1397 |
| hybrid+pgq | 90.9 | 1.00 | 1.00 | place:amsterdam-1650, place:antwerp-1500-1568, machine:bank-of-amsterdam-1609, machine:amsterdam-bourse-1602, machine:central-bank-wisselbank-merchant-1609, place:london-1900, place:new-york-city-2000, machine:dutch-republic-1581, place:digital-network-place-2020, machine:italian-city-state-banking-medici-1397 |

### cross-era-bell-system-successor
`must_appear_in_top_10`: machine:bell-system-att-1876

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 75.2 | 1.00 | 1.00 | machine:bell-system-att-1876, machine:broadcast-media-bbc-rca-1922, place:silicon-valley-1990, machine:icann-ietf-w3c-internet-governance-1998, machine:university-platform-bayh-dole-1980, machine:royal-mail-1660, machine:info-substrate-newspaper-broadcast-1830, machine:info-substrate-social-platform-1995, machine:pluralism-substrate-infrastructure-class, machine:visa-mastercard-payment-rails |
| vss | 76.2 | 1.00 | 1.00 | machine:bell-system-att-1876, machine:broadcast-media-bbc-rca-1922, place:silicon-valley-1990, machine:icann-ietf-w3c-internet-governance-1998, machine:university-platform-bayh-dole-1980, machine:royal-mail-1660, machine:info-substrate-newspaper-broadcast-1830, machine:info-substrate-social-platform-1995, machine:pluralism-substrate-infrastructure-class, machine:visa-mastercard-payment-rails |
| fts | 12.1 | 1.00 | 1.00 | machine:bell-system-att-1876, machine:ipcc-climate-science-machine-1988, machine:royal-mail-1660, machine:cross-era-prediction-collective-class, machine:dawn-machine-substrate-knowledge-class, place:silicon-valley-1990, machine:apple-device-services-complex-1984, machine:university-open-knowledge-LM-EXTRAP, machine:broadcast-media-bbc-rca-1922, machine:national-gas-pipeline-network-1920s |
| hybrid | 86.8 | 1.00 | 1.00 | machine:bell-system-att-1876, place:silicon-valley-1990, machine:royal-mail-1660, machine:broadcast-media-bbc-rca-1922, machine:apple-device-services-complex-1984, machine:dawn-machine-substrate-knowledge-class, machine:low-tech-magazine-instance-2007, machine:standard-oil-1870, machine:permacomputing-collective-class, machine:ipcc-climate-science-machine-1988 |
| hybrid+pgq | 88.4 | 1.00 | 1.00 | machine:bell-system-att-1876, place:silicon-valley-1990, machine:royal-mail-1660, machine:broadcast-media-bbc-rca-1922, machine:apple-device-services-complex-1984, machine:dawn-machine-substrate-knowledge-class, machine:low-tech-magazine-instance-2007, machine:standard-oil-1870, machine:permacomputing-collective-class, machine:ipcc-climate-science-machine-1988 |

### cross-era-tsmc-mm-analog
`must_appear_in_top_10`: machine:tsmc-advanced-semiconductor-foundry-1987, machine:standard-oil-1870

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 76.2 | 0.50 | 1.00 | machine:tsmc-advanced-semiconductor-foundry-1987, machine:asml-euv-lithography-monopoly-2019, machine:smic-china-semiconductor-foundry-2000, place:silicon-valley-1990, machine:electronics-assembly-system-1966, machine:apple-device-services-complex-1984, machine:low-tech-magazine-instance-2007, machine:university-platform-bayh-dole-1980, machine:standard-oil-1870, machine:foxconn-global-assembly-platform-1988 |
| vss | 75.0 | 0.50 | 1.00 | machine:tsmc-advanced-semiconductor-foundry-1987, machine:asml-euv-lithography-monopoly-2019, machine:smic-china-semiconductor-foundry-2000, place:silicon-valley-1990, machine:electronics-assembly-system-1966, machine:apple-device-services-complex-1984, machine:low-tech-magazine-instance-2007, machine:university-platform-bayh-dole-1980, machine:standard-oil-1870, machine:foxconn-global-assembly-platform-1988 |
| fts | 12.3 | 1.00 | 1.00 | machine:asml-euv-lithography-monopoly-2019, machine:tsmc-advanced-semiconductor-foundry-1987, machine:smic-china-semiconductor-foundry-2000, machine:periodic-table-mendeleev-1869, machine:standard-oil-1870, machine:apple-device-services-complex-1984, machine:national-gas-pipeline-network-1920s, machine:aws-cloud-infrastructure-2006, machine:p2p-energy-grid-class, machine:info-substrate-scribal-pre-1450 |
| hybrid | 84.7 | 1.00 | 1.00 | machine:asml-euv-lithography-monopoly-2019, machine:tsmc-advanced-semiconductor-foundry-1987, machine:smic-china-semiconductor-foundry-2000, machine:apple-device-services-complex-1984, machine:standard-oil-1870, machine:aws-cloud-infrastructure-2006, machine:london-times-1785, machine:info-substrate-print-gutenberg-1450, place:silicon-valley-1990, machine:periodic-table-mendeleev-1869 |
| hybrid+pgq | 88.6 | 1.00 | 1.00 | machine:tsmc-advanced-semiconductor-foundry-1987, machine:asml-euv-lithography-monopoly-2019, machine:smic-china-semiconductor-foundry-2000, machine:apple-device-services-complex-1984, machine:standard-oil-1870, machine:aws-cloud-infrastructure-2006, machine:london-times-1785, machine:info-substrate-print-gutenberg-1450, place:silicon-valley-1990, machine:periodic-table-mendeleev-1869 |

### succession-world-economy-hub
`must_appear_in_top_10`: machine:venice-1500-maritime-trade, place:antwerp-1500-1568, place:amsterdam-1650, place:london-1900, place:new-york-city-2000, place:digital-network-place-2020

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 75.1 | 0.83 | 1.00 | place:amsterdam-1650, place:antwerp-1500-1568, place:london-1900, machine:venice-1500-maritime-trade, place:new-york-city-2000, machine:amsterdam-bourse-1602, path:silk-spice-route-eastward-1500, place:silicon-valley-1990, place:digital-network-place-2020, machine:hanseatic-league-1356 |
| vss | 75.3 | 0.83 | 1.00 | place:amsterdam-1650, place:antwerp-1500-1568, place:london-1900, machine:venice-1500-maritime-trade, place:new-york-city-2000, machine:amsterdam-bourse-1602, path:silk-spice-route-eastward-1500, place:silicon-valley-1990, place:digital-network-place-2020, machine:hanseatic-league-1356 |
| fts | 12.4 | 0.67 | 1.00 | place:antwerp-1500-1568, place:amsterdam-1650, place:digital-network-place-2020, place:silicon-valley-1990, place:london-1900, machine:venice-1500-maritime-trade, machine:repair-cafe-network-class, place:new-york-city-2000, machine:london-times-1785, machine:retrieval-knowledge-commons-class |
| hybrid | 84.2 | 0.83 | 1.00 | place:antwerp-1500-1568, place:amsterdam-1650, place:london-1900, machine:venice-1500-maritime-trade, place:digital-network-place-2020, place:silicon-valley-1990, place:new-york-city-2000, machine:bank-of-amsterdam-1609, machine:italian-city-state-banking-medici-1397, machine:amsterdam-bourse-1602 |
| hybrid+pgq | 86.6 | 0.83 | 1.00 | place:amsterdam-1650, place:antwerp-1500-1568, place:london-1900, machine:venice-1500-maritime-trade, place:digital-network-place-2020, place:silicon-valley-1990, place:new-york-city-2000, machine:bank-of-amsterdam-1609, machine:italian-city-state-banking-medici-1397, machine:amsterdam-bourse-1602 |

### succession-currency-of-trust
`must_appear_in_top_10`: machine:bills-of-exchange-1300s, machine:central-bank-wisselbank-merchant-1609, machine:central-bank-boe-gold-1844, machine:central-bank-fiat-post-nixon-1971, machine:central-bank-digital-EXTRAP, machine:stablecoin-issuer-class

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 75.3 | 0.67 | 0.83 | machine:central-bank-fiat-post-nixon-1971, machine:central-bank-boe-gold-1844, machine:central-bank-digital-EXTRAP, machine:central-bank-wisselbank-merchant-1609, machine:bretton-woods-system-1944, machine:stablecoin-issuer-class, machine:gold-standard-system-1870, machine:federal-reserve-system-1913, machine:bank-of-amsterdam-1609, machine:world-bank-imf-complex-1944 |
| vss | 75.7 | 0.67 | 0.83 | machine:central-bank-fiat-post-nixon-1971, machine:central-bank-boe-gold-1844, machine:central-bank-digital-EXTRAP, machine:central-bank-wisselbank-merchant-1609, machine:bretton-woods-system-1944, machine:stablecoin-issuer-class, machine:gold-standard-system-1870, machine:federal-reserve-system-1913, machine:bank-of-amsterdam-1609, machine:world-bank-imf-complex-1944 |
| fts | 12.0 | 0.50 | 0.83 | machine:stablecoin-issuer-class, machine:central-bank-digital-EXTRAP, machine:central-bank-fiat-post-nixon-1971, machine:federal-reserve-system-1913, machine:bank-of-amsterdam-1609, machine:central-bank-wisselbank-merchant-1609, machine:gold-standard-system-1870, machine:central-bank-boe-gold-1844, machine:bretton-woods-system-1944, machine:owenite-cooperatives-1825 |
| hybrid | 85.5 | 0.83 | 0.83 | machine:central-bank-fiat-post-nixon-1971, machine:central-bank-digital-EXTRAP, machine:stablecoin-issuer-class, machine:central-bank-boe-gold-1844, machine:central-bank-wisselbank-merchant-1609, machine:federal-reserve-system-1913, machine:bretton-woods-system-1944, machine:bank-of-amsterdam-1609, machine:gold-standard-system-1870, place:london-1900 |
| hybrid+pgq | 87.7 | 0.83 | 0.83 | machine:central-bank-fiat-post-nixon-1971, machine:central-bank-digital-EXTRAP, machine:stablecoin-issuer-class, machine:central-bank-boe-gold-1844, machine:central-bank-wisselbank-merchant-1609, machine:federal-reserve-system-1913, machine:bank-of-amsterdam-1609, machine:bretton-woods-system-1944, machine:gold-standard-system-1870, place:london-1900 |

### coupling-silicon-supply-chain
`must_appear_in_top_10`: machine:asml-euv-lithography-monopoly-2019, machine:tsmc-advanced-semiconductor-foundry-1987, machine:foxconn-global-assembly-platform-1988, machine:apple-device-services-complex-1984

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 75.1 | 1.00 | 1.00 | machine:asml-euv-lithography-monopoly-2019, machine:foxconn-global-assembly-platform-1988, machine:tsmc-advanced-semiconductor-foundry-1987, machine:apple-device-services-complex-1984, machine:smic-china-semiconductor-foundry-2000, place:silicon-valley-1990, machine:electronics-assembly-system-1966, machine:open-hardware-fab-collective-class, machine:chinese-ai-labs-collective-2023, machine:ontological-doubt-infrastructure-class |
| vss | 75.7 | 1.00 | 1.00 | machine:asml-euv-lithography-monopoly-2019, machine:foxconn-global-assembly-platform-1988, machine:tsmc-advanced-semiconductor-foundry-1987, machine:apple-device-services-complex-1984, machine:smic-china-semiconductor-foundry-2000, place:silicon-valley-1990, machine:electronics-assembly-system-1966, machine:open-hardware-fab-collective-class, machine:chinese-ai-labs-collective-2023, machine:ontological-doubt-infrastructure-class |
| fts | 11.7 | 0.75 | 1.00 | machine:tsmc-advanced-semiconductor-foundry-1987, machine:apple-device-services-complex-1984, place:silicon-valley-1990, machine:asml-euv-lithography-monopoly-2019, machine:periodic-table-mendeleev-1869, machine:smic-china-semiconductor-foundry-2000, machine:foxconn-global-assembly-platform-1988, machine:liveness-fluctuation-tolerance-class, machine:electronics-assembly-system-1966, machine:open-hardware-fab-collective-class |
| hybrid | 85.2 | 1.00 | 1.00 | machine:tsmc-advanced-semiconductor-foundry-1987, machine:asml-euv-lithography-monopoly-2019, machine:apple-device-services-complex-1984, machine:foxconn-global-assembly-platform-1988, place:silicon-valley-1990, machine:smic-china-semiconductor-foundry-2000, machine:electronics-assembly-system-1966, machine:open-hardware-fab-collective-class, machine:repair-cafe-network-class, machine:permacomputing-collective-class |
| hybrid+pgq | 87.5 | 1.00 | 1.00 | machine:tsmc-advanced-semiconductor-foundry-1987, machine:asml-euv-lithography-monopoly-2019, machine:apple-device-services-complex-1984, machine:foxconn-global-assembly-platform-1988, place:silicon-valley-1990, machine:smic-china-semiconductor-foundry-2000, machine:electronics-assembly-system-1966, machine:open-hardware-fab-collective-class, machine:repair-cafe-network-class, machine:permacomputing-collective-class |

### coupling-aws-downstream
`must_appear_in_top_10`: machine:aws-cloud-infrastructure-2006

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 75.6 | 1.00 | 1.00 | machine:aws-cloud-infrastructure-2006, machine:aws-s3-instance-2006, machine:amazon-commerce-platform-1994, machine:pluralism-substrate-infrastructure-class, machine:microsoft-azure-cloud-2010, machine:fediverse-protocol-collective-class, machine:ontological-doubt-infrastructure-class, machine:open-source-ecosystem-class, machine:llm-inference-platform-class, place:silicon-valley-1990 |
| vss | 76.4 | 1.00 | 1.00 | machine:aws-cloud-infrastructure-2006, machine:aws-s3-instance-2006, machine:amazon-commerce-platform-1994, machine:pluralism-substrate-infrastructure-class, machine:microsoft-azure-cloud-2010, machine:fediverse-protocol-collective-class, machine:ontological-doubt-infrastructure-class, machine:open-source-ecosystem-class, machine:llm-inference-platform-class, place:silicon-valley-1990 |
| fts | 12.0 | 0.00 | 0.00 | machine:joint-stock-company-platform-1980, machine:llm-inference-platform-class, place:silicon-valley-1990, machine:chatgpt-instance-2022, machine:claude-instance-2024, machine:info-substrate-genai-EXTRAP, machine:low-tech-magazine-instance-2007, machine:decentralized-science-platform-class, machine:llm-public-good-coop-class, machine:rewilding-fraction-state-monitor-class |
| hybrid | 85.7 | 0.00 | 1.00 | machine:llm-inference-platform-class, place:silicon-valley-1990, machine:aws-s3-instance-2006, machine:claude-instance-2024, machine:llm-public-good-coop-class, machine:permacomputing-collective-class, machine:aws-cloud-infrastructure-2006, machine:joint-stock-company-platform-1980, machine:amazon-commerce-platform-1994, machine:chatgpt-instance-2022 |
| hybrid+pgq | 87.7 | 0.00 | 1.00 | machine:llm-inference-platform-class, place:silicon-valley-1990, machine:aws-s3-instance-2006, machine:claude-instance-2024, machine:llm-public-good-coop-class, machine:permacomputing-collective-class, machine:joint-stock-company-platform-1980, machine:aws-cloud-infrastructure-2006, machine:amazon-commerce-platform-1994, machine:chatgpt-instance-2022 |

### stress-bell-pattern-reappearing
`must_appear_in_top_10`: machine:bell-system-att-1876, machine:google-search-advertising-1998

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 74.7 | 1.00 | 1.00 | machine:bell-system-att-1876, machine:google-search-advertising-1998, machine:broadcast-media-bbc-rca-1922, machine:alibaba-commerce-ecosystem-1999, machine:youtube-video-platform-2005, machine:meta-social-media-platform-2004, machine:aws-cloud-infrastructure-2006, machine:eu-gdpr-regulatory-apparatus-2018, place:silicon-valley-1990, machine:standard-oil-1870 |
| vss | 76.2 | 1.00 | 1.00 | machine:bell-system-att-1876, machine:google-search-advertising-1998, machine:broadcast-media-bbc-rca-1922, machine:alibaba-commerce-ecosystem-1999, machine:youtube-video-platform-2005, machine:meta-social-media-platform-2004, machine:aws-cloud-infrastructure-2006, machine:eu-gdpr-regulatory-apparatus-2018, place:silicon-valley-1990, machine:standard-oil-1870 |
| fts | 11.6 | 0.50 | 0.50 | machine:google-search-advertising-1998, machine:gemini-instance-2023, machine:amazon-commerce-platform-1994, machine:london-times-1785, machine:apple-device-services-complex-1984, machine:royal-geographic-society-1830, machine:civic-cred-protocol-class, machine:visa-mastercard-payment-rails, machine:stablecoin-issuer-class, machine:transition-foresight-network-class |
| hybrid | 84.7 | 1.00 | 1.00 | machine:google-search-advertising-1998, machine:bell-system-att-1876, machine:apple-device-services-complex-1984, machine:gemini-instance-2023, machine:youtube-video-platform-2005, machine:broadcast-media-bbc-rca-1922, machine:amazon-commerce-platform-1994, machine:london-times-1785, machine:alibaba-commerce-ecosystem-1999, machine:meta-social-media-platform-2004 |
| hybrid+pgq | 87.1 | 1.00 | 1.00 | machine:google-search-advertising-1998, machine:bell-system-att-1876, machine:apple-device-services-complex-1984, machine:gemini-instance-2023, machine:youtube-video-platform-2005, machine:broadcast-media-bbc-rca-1922, machine:amazon-commerce-platform-1994, machine:london-times-1785, machine:alibaba-commerce-ecosystem-1999, machine:meta-social-media-platform-2004 |

### stress-eic-overstretch-belt-road
`must_appear_in_top_10`: machine:east-india-company-1600, machine:belt-road-infrastructure-initiative-2013

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 74.9 | 1.00 | 1.00 | machine:east-india-company-1600, machine:belt-road-infrastructure-initiative-2013, machine:british-empire-state-machine-1815, machine:indian-colonial-railway-state-1853, machine:east-india-company-instance-1709, machine:brics-informal-coordination-2009, machine:mercantilist-trade-policy-1664, machine:mughal-revenue-jagir-system-1556, path:silk-spice-route-eastward-1500, machine:world-bank-imf-complex-1944 |
| vss | 76.2 | 1.00 | 1.00 | machine:east-india-company-1600, machine:belt-road-infrastructure-initiative-2013, machine:british-empire-state-machine-1815, machine:indian-colonial-railway-state-1853, machine:east-india-company-instance-1709, machine:brics-informal-coordination-2009, machine:mercantilist-trade-policy-1664, machine:mughal-revenue-jagir-system-1556, path:silk-spice-route-eastward-1500, machine:world-bank-imf-complex-1944 |
| fts | 11.7 | 1.00 | 1.00 | machine:belt-road-infrastructure-initiative-2013, machine:indian-colonial-railway-state-1853, machine:east-india-company-1600, machine:mughal-revenue-jagir-system-1556, machine:east-india-company-instance-1709, machine:mercantilist-trade-policy-1664, machine:british-empire-state-machine-1815, machine:manchester-cotton-mill-complex-1780, machine:cadastral-system-norman-1086, machine:alibaba-commerce-ecosystem-1999 |
| hybrid | 85.0 | 1.00 | 1.00 | machine:belt-road-infrastructure-initiative-2013, machine:east-india-company-1600, machine:indian-colonial-railway-state-1853, machine:british-empire-state-machine-1815, machine:east-india-company-instance-1709, machine:mughal-revenue-jagir-system-1556, machine:mercantilist-trade-policy-1664, machine:brics-informal-coordination-2009, machine:manchester-cotton-mill-complex-1780, machine:massachusetts-bay-company-1629 |
| hybrid+pgq | 87.2 | 1.00 | 1.00 | machine:belt-road-infrastructure-initiative-2013, machine:east-india-company-1600, machine:indian-colonial-railway-state-1853, machine:british-empire-state-machine-1815, machine:east-india-company-instance-1709, machine:mughal-revenue-jagir-system-1556, machine:mercantilist-trade-policy-1664, machine:brics-informal-coordination-2009, machine:manchester-cotton-mill-complex-1780, machine:massachusetts-bay-company-1629 |

### substrate-attention-extraction-and-inversion
`must_appear_in_top_10`: machine:meta-social-media-platform-2004, machine:google-search-advertising-1998, machine:bytedance-tiktok-algorithm-2012, machine:info-substrate-social-platform-1995

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 74.6 | 0.00 | 0.00 | machine:liveness-temporal-coupling-collective-class, machine:info-substrate-genai-EXTRAP, machine:llm-inference-platform-class, machine:proletarianization-reversal-class, machine:ontological-doubt-infrastructure-class, machine:real-autonomy-flow-class, machine:llm-public-good-coop-class, machine:cooperative-platform-class, machine:capture-resistance-protocol-class, machine:low-tech-magazine-instance-2007 |
| vss | 75.5 | 0.00 | 0.00 | machine:liveness-temporal-coupling-collective-class, machine:info-substrate-genai-EXTRAP, machine:llm-inference-platform-class, machine:proletarianization-reversal-class, machine:ontological-doubt-infrastructure-class, machine:real-autonomy-flow-class, machine:llm-public-good-coop-class, machine:cooperative-platform-class, machine:capture-resistance-protocol-class, machine:low-tech-magazine-instance-2007 |
| fts | 12.0 | 0.00 | 0.00 | machine:university-open-knowledge-LM-EXTRAP, machine:slow-knowledge-school-class, machine:liveness-fluctuation-tolerance-class, machine:repair-cafe-network-class, machine:liveness-temporal-coupling-collective-class, machine:gramsci-gap-bridging-collective-class, machine:mutual-aid-protocol-extension-class, machine:argument-of-progress-collective-class, place:digital-network-place-2020, machine:dawn-machine-substrate-knowledge-class |
| hybrid | 85.3 | 0.00 | 0.00 | machine:liveness-temporal-coupling-collective-class, machine:proletarianization-reversal-class, machine:slow-knowledge-school-class, machine:dawn-machine-substrate-knowledge-class, machine:gramsci-gap-bridging-collective-class, machine:cooperative-platform-class, machine:pluralism-substrate-coordination-class, machine:fediverse-protocol-collective-class, machine:retrieval-knowledge-commons-class, machine:university-open-knowledge-LM-EXTRAP |
| hybrid+pgq | 87.5 | 0.00 | 0.00 | machine:liveness-temporal-coupling-collective-class, machine:proletarianization-reversal-class, machine:slow-knowledge-school-class, machine:dawn-machine-substrate-knowledge-class, machine:gramsci-gap-bridging-collective-class, machine:cooperative-platform-class, machine:pluralism-substrate-coordination-class, machine:fediverse-protocol-collective-class, machine:retrieval-knowledge-commons-class, machine:university-open-knowledge-LM-EXTRAP |

### substrate-bioregional-as-proto-lm
`must_appear_in_top_10`: machine:bioregional-rewilding-2020, machine:knepp-estate-rewilding-2001

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 74.9 | 0.50 | 0.50 | machine:bioregional-rewilding-2020, machine:rewilding-project-network-class, machine:rewilding-fraction-state-monitor-class, machine:new-nature-density-collective-class, machine:proletarianization-reversal-class, machine:real-autonomy-flow-class, machine:water-stewardship-watershed-class, machine:bioregional-permaculture-collective-class, machine:permacomputing-collective-class, machine:conservation-ngo-1960 |
| vss | 76.1 | 0.50 | 0.50 | machine:bioregional-rewilding-2020, machine:rewilding-project-network-class, machine:rewilding-fraction-state-monitor-class, machine:new-nature-density-collective-class, machine:proletarianization-reversal-class, machine:real-autonomy-flow-class, machine:water-stewardship-watershed-class, machine:bioregional-permaculture-collective-class, machine:permacomputing-collective-class, machine:conservation-ngo-1960 |
| fts | 11.6 | 0.00 | 0.50 | machine:bioregional-permaculture-collective-class, machine:proletarianization-reversal-class, machine:new-nature-density-collective-class, machine:real-autonomy-flow-class, machine:rewilding-fraction-state-monitor-class, machine:water-stewardship-watershed-class, machine:slow-knowledge-school-class, machine:bioregional-rewilding-2020, machine:gleaning-collective-class, machine:argument-of-progress-collective-class |
| hybrid | 85.1 | 0.50 | 0.50 | machine:proletarianization-reversal-class, machine:new-nature-density-collective-class, machine:rewilding-fraction-state-monitor-class, machine:bioregional-permaculture-collective-class, machine:bioregional-rewilding-2020, machine:real-autonomy-flow-class, machine:water-stewardship-watershed-class, machine:gleaning-collective-class, machine:ontological-doubt-infrastructure-class, machine:repair-cafe-network-class |
| hybrid+pgq | 87.6 | 0.50 | 0.50 | machine:proletarianization-reversal-class, machine:new-nature-density-collective-class, machine:rewilding-fraction-state-monitor-class, machine:bioregional-permaculture-collective-class, machine:bioregional-rewilding-2020, machine:real-autonomy-flow-class, machine:water-stewardship-watershed-class, machine:gleaning-collective-class, machine:ontological-doubt-infrastructure-class, machine:repair-cafe-network-class |

### counterfactual-no-bourse-1602
`must_appear_in_top_10`: machine:amsterdam-bourse-1602, machine:joint-stock-company-mercantile-1602, machine:italian-city-state-banking-medici-1397, machine:east-india-company-1600, machine:bills-of-exchange-1300s

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 75.0 | 0.20 | 0.60 | machine:amsterdam-bourse-1602, place:amsterdam-1650, place:antwerp-1500-1568, machine:bank-of-amsterdam-1609, machine:central-bank-wisselbank-merchant-1609, machine:italian-city-state-banking-medici-1397, place:london-1900, machine:venice-1500-maritime-trade, machine:east-india-company-instance-1709, machine:joint-stock-company-mercantile-1602 |
| vss | 75.2 | 0.20 | 0.60 | machine:amsterdam-bourse-1602, place:amsterdam-1650, place:antwerp-1500-1568, machine:bank-of-amsterdam-1609, machine:central-bank-wisselbank-merchant-1609, machine:italian-city-state-banking-medici-1397, place:london-1900, machine:venice-1500-maritime-trade, machine:east-india-company-instance-1709, machine:joint-stock-company-mercantile-1602 |
| fts | 11.5 | 0.20 | 0.60 | place:antwerp-1500-1568, place:amsterdam-1650, machine:amsterdam-bourse-1602, machine:nyse-market-maker-1792, machine:hudsons-bay-company-1670, machine:dutch-republic-1581, machine:medieval-guilds-european-1100, machine:double-entry-bookkeeping-1494, machine:joint-stock-company-mercantile-1602, machine:italian-city-state-banking-medici-1397 |
| hybrid | 85.1 | 0.40 | 0.80 | machine:amsterdam-bourse-1602, place:antwerp-1500-1568, place:amsterdam-1650, machine:italian-city-state-banking-medici-1397, place:london-1900, machine:nyse-market-maker-1792, machine:joint-stock-company-mercantile-1602, machine:bank-of-amsterdam-1609, machine:east-india-company-1600, place:new-york-city-2000 |
| hybrid+pgq | 87.3 | 0.40 | 0.80 | place:antwerp-1500-1568, machine:amsterdam-bourse-1602, place:amsterdam-1650, machine:italian-city-state-banking-medici-1397, place:london-1900, machine:nyse-market-maker-1792, machine:joint-stock-company-mercantile-1602, machine:bank-of-amsterdam-1609, machine:east-india-company-1600, place:new-york-city-2000 |

### new-machine-proto-lm-candidates-2026
`must_appear_in_top_10`: machine:bioregional-rewilding-2020, machine:low-tech-magazine-instance-2007, machine:mutual-aid-network-scale-class, machine:capture-resistance-protocol-class

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 75.3 | 0.25 | 0.25 | machine:liveness-temporal-coupling-collective-class, machine:ontological-doubt-infrastructure-class, machine:proletarianization-reversal-class, machine:llm-inference-platform-class, machine:low-tech-magazine-instance-2007, machine:pluralism-substrate-coordination-class, machine:llm-public-good-coop-class, machine:permacomputing-collective-class, machine:dawn-machine-substrate-knowledge-class, machine:argument-of-progress-public-class |
| vss | 76.1 | 0.25 | 0.25 | machine:liveness-temporal-coupling-collective-class, machine:ontological-doubt-infrastructure-class, machine:proletarianization-reversal-class, machine:llm-inference-platform-class, machine:low-tech-magazine-instance-2007, machine:pluralism-substrate-coordination-class, machine:llm-public-good-coop-class, machine:permacomputing-collective-class, machine:dawn-machine-substrate-knowledge-class, machine:argument-of-progress-public-class |
| fts | 12.5 | 0.00 | 0.25 | machine:edit-language-collective-class, machine:retrieval-knowledge-commons-class, machine:liveness-temporal-coupling-collective-class, machine:liveness-fluctuation-tolerance-class, machine:llm-public-good-coop-class, machine:real-autonomy-flow-class, machine:bytedance-tiktok-algorithm-2012, machine:capture-resistance-protocol-class, machine:self-organized-criticality-flow-class, machine:chatgpt-instance-2022 |
| hybrid | 87.0 | 0.50 | 0.50 | machine:liveness-temporal-coupling-collective-class, machine:llm-public-good-coop-class, machine:low-tech-magazine-instance-2007, machine:capture-resistance-protocol-class, machine:llm-inference-platform-class, machine:dawn-machine-substrate-knowledge-class, machine:real-autonomy-flow-class, machine:decentralized-science-platform-class, machine:edit-language-collective-class, machine:retrieval-knowledge-commons-class |
| hybrid+pgq | 87.8 | 0.50 | 0.50 | machine:liveness-temporal-coupling-collective-class, machine:llm-public-good-coop-class, machine:low-tech-magazine-instance-2007, machine:capture-resistance-protocol-class, machine:llm-inference-platform-class, machine:dawn-machine-substrate-knowledge-class, machine:real-autonomy-flow-class, machine:decentralized-science-platform-class, machine:edit-language-collective-class, machine:ontological-doubt-infrastructure-class |

### story-attention-inversion-2050-city
`must_appear_in_top_10`: machine:meta-social-media-platform-2004, machine:bytedance-tiktok-algorithm-2012, machine:slow-knowledge-school-class

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 75.9 | 0.00 | 0.00 | place:new-york-city-2000, machine:new-nature-density-collective-class, machine:real-autonomy-flow-class, place:digital-network-place-2020, machine:proletarianization-reversal-class, machine:ontological-doubt-infrastructure-class, machine:low-tech-magazine-instance-2007, machine:cross-era-prediction-collective-class, place:silicon-valley-1990, machine:degrowth-municipalism-class |
| vss | 75.0 | 0.00 | 0.00 | place:new-york-city-2000, machine:new-nature-density-collective-class, machine:real-autonomy-flow-class, place:digital-network-place-2020, machine:proletarianization-reversal-class, machine:ontological-doubt-infrastructure-class, machine:low-tech-magazine-instance-2007, machine:cross-era-prediction-collective-class, place:silicon-valley-1990, machine:degrowth-municipalism-class |
| fts | 11.9 | 0.33 | 0.33 | machine:slow-knowledge-school-class, machine:mutual-aid-protocol-extension-class, machine:edit-language-collective-class, machine:dawn-machine-substrate-knowledge-class, machine:cross-era-prediction-collective-class, machine:low-tech-magazine-instance-2007, machine:proletarianization-reversal-class, machine:info-substrate-genai-EXTRAP, place:digital-network-place-2020, machine:liveness-temporal-coupling-collective-class |
| hybrid | 85.3 | 0.33 | 0.33 | machine:proletarianization-reversal-class, place:digital-network-place-2020, machine:cross-era-prediction-collective-class, machine:low-tech-magazine-instance-2007, machine:slow-knowledge-school-class, machine:new-nature-density-collective-class, place:new-york-city-2000, machine:mutual-aid-protocol-extension-class, machine:real-autonomy-flow-class, machine:edit-language-collective-class |
| hybrid+pgq | 87.5 | 0.33 | 0.33 | machine:proletarianization-reversal-class, place:digital-network-place-2020, machine:cross-era-prediction-collective-class, machine:low-tech-magazine-instance-2007, machine:slow-knowledge-school-class, machine:new-nature-density-collective-class, place:new-york-city-2000, machine:mutual-aid-protocol-extension-class, machine:edit-language-collective-class, machine:real-autonomy-flow-class |

### story-fall-of-the-global-city-hub
`must_appear_in_top_10`: place:amsterdam-1650, place:london-1900, place:new-york-city-2000, place:digital-network-place-2020

| mode | ms | r@5 | r@10 | top-10 |
|---|---:|---:|---:|---|
| plain | 78.4 | 0.75 | 0.75 | place:digital-network-place-2020, place:new-york-city-2000, place:silicon-valley-1990, place:london-1900, place:antwerp-1500-1568, machine:icann-ietf-w3c-internet-governance-1998, machine:transition-foresight-network-class, machine:university-platform-bayh-dole-1980, machine:gramsci-gap-bridging-collective-class, machine:real-autonomy-flow-class |
| vss | 76.0 | 0.75 | 0.75 | place:digital-network-place-2020, place:new-york-city-2000, place:silicon-valley-1990, place:london-1900, place:antwerp-1500-1568, machine:icann-ietf-w3c-internet-governance-1998, machine:transition-foresight-network-class, machine:university-platform-bayh-dole-1980, machine:gramsci-gap-bridging-collective-class, machine:real-autonomy-flow-class |
| fts | 11.6 | 0.75 | 1.00 | place:digital-network-place-2020, place:amsterdam-1650, place:antwerp-1500-1568, place:new-york-city-2000, place:silicon-valley-1990, machine:national-park-1872, machine:dawn-machine-substrate-knowledge-class, place:london-1900, machine:edit-language-collective-class, machine:gramsci-gap-bridging-collective-class |
| hybrid | 85.7 | 0.75 | 1.00 | place:digital-network-place-2020, place:new-york-city-2000, place:silicon-valley-1990, place:antwerp-1500-1568, place:london-1900, place:amsterdam-1650, machine:gramsci-gap-bridging-collective-class, machine:real-autonomy-flow-class, machine:degrowth-municipalism-class, machine:new-nature-density-collective-class |
| hybrid+pgq | 87.5 | 0.75 | 1.00 | place:digital-network-place-2020, place:new-york-city-2000, place:silicon-valley-1990, place:antwerp-1500-1568, place:london-1900, place:amsterdam-1650, machine:gramsci-gap-bridging-collective-class, machine:real-autonomy-flow-class, machine:degrowth-municipalism-class, machine:new-nature-density-collective-class |

## Method notes
- `plain` runs `array_distance` over a TEMP-table copy of `embeddings` so the HNSW index is bypassed (apples-to-apples scan).
- `hybrid` is VSS-top20 + FTS-top20 fused with Reciprocal Rank Fusion (k=60), final top-10.
- `hybrid+pgq` is the canonical `site/poc/retrieval.sql` — RRF fused, then 1-hop edge expansion through `entities`/`edges`, then re-score. (We use raw edge expansion instead of duckpgq GRAPH_TABLE per POC_PLAN §5's allowance to swap if simpler.)
- Latency is median of N=3 trials; p99 reported as max-of-3. Run on the same machine as the .duckdb file (no Quack round-trip; see `bench_quack_overhead.py`).

## HTTP wire overhead (was POC_PLAN §13c Quack overhead)

_100 trials each, canonical hybrid SQL._

| mode | median ms | p99 ms | min ms | max ms |
|---|---:|---:|---:|---:|
| direct (in-process) | 91.11 | 95.24 | 88.69 | 98.54 |
| via HTTP /api/retrieve | 91.45 | 93.92 | 89.56 | 95.45 |

**Median HTTP overhead: +0.33 ms** (1.00× direct).
