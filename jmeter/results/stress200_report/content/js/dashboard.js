/*
   Licensed to the Apache Software Foundation (ASF) under one or more
   contributor license agreements.  See the NOTICE file distributed with
   this work for additional information regarding copyright ownership.
   The ASF licenses this file to You under the Apache License, Version 2.0
   (the "License"); you may not use this file except in compliance with
   the License.  You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
*/
var showControllersOnly = false;
var seriesFilter = "";
var filtersOnlySampleSeries = true;

/*
 * Add header in statistics table to group metrics by category
 * format
 *
 */
function summaryTableHeader(header) {
    var newRow = header.insertRow(-1);
    newRow.className = "tablesorter-no-sort";
    var cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Requests";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 3;
    cell.innerHTML = "Executions";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 7;
    cell.innerHTML = "Response Times (ms)";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Throughput";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 2;
    cell.innerHTML = "Network (KB/sec)";
    newRow.appendChild(cell);
}

/*
 * Populates the table identified by id parameter with the specified data and
 * format
 *
 */
function createTable(table, info, formatter, defaultSorts, seriesIndex, headerCreator) {
    var tableRef = table[0];

    // Create header and populate it with data.titles array
    var header = tableRef.createTHead();

    // Call callback is available
    if(headerCreator) {
        headerCreator(header);
    }

    var newRow = header.insertRow(-1);
    for (var index = 0; index < info.titles.length; index++) {
        var cell = document.createElement('th');
        cell.innerHTML = info.titles[index];
        newRow.appendChild(cell);
    }

    var tBody;

    // Create overall body if defined
    if(info.overall){
        tBody = document.createElement('tbody');
        tBody.className = "tablesorter-no-sort";
        tableRef.appendChild(tBody);
        var newRow = tBody.insertRow(-1);
        var data = info.overall.data;
        for(var index=0;index < data.length; index++){
            var cell = newRow.insertCell(-1);
            cell.innerHTML = formatter ? formatter(index, data[index]): data[index];
        }
    }

    // Create regular body
    tBody = document.createElement('tbody');
    tableRef.appendChild(tBody);

    var regexp;
    if(seriesFilter) {
        regexp = new RegExp(seriesFilter, 'i');
    }
    // Populate body with data.items array
    for(var index=0; index < info.items.length; index++){
        var item = info.items[index];
        if((!regexp || filtersOnlySampleSeries && !info.supportsControllersDiscrimination || regexp.test(item.data[seriesIndex]))
                &&
                (!showControllersOnly || !info.supportsControllersDiscrimination || item.isController)){
            if(item.data.length > 0) {
                var newRow = tBody.insertRow(-1);
                for(var col=0; col < item.data.length; col++){
                    var cell = newRow.insertCell(-1);
                    cell.innerHTML = formatter ? formatter(col, item.data[col]) : item.data[col];
                }
            }
        }
    }

    // Add support of columns sort
    table.tablesorter({sortList : defaultSorts});
}

$(document).ready(function() {

    // Customize table sorter default options
    $.extend( $.tablesorter.defaults, {
        theme: 'blue',
        cssInfoBlock: "tablesorter-no-sort",
        widthFixed: true,
        widgets: ['zebra']
    });

    var data = {"OkPercent": 99.74608418991679, "KoPercent": 0.25391581008321096};
    var dataset = [
        {
            "label" : "FAIL",
            "data" : data.KoPercent,
            "color" : "#FF6347"
        },
        {
            "label" : "PASS",
            "data" : data.OkPercent,
            "color" : "#9ACD32"
        }];
    $.plot($("#flot-requests-summary"), dataset, {
        series : {
            pie : {
                show : true,
                radius : 1,
                label : {
                    show : true,
                    radius : 3 / 4,
                    formatter : function(label, series) {
                        return '<div style="font-size:8pt;text-align:center;padding:2px;color:white;">'
                            + label
                            + '<br/>'
                            + Math.round10(series.percent, -2)
                            + '%</div>';
                    },
                    background : {
                        opacity : 0.5,
                        color : '#000'
                    }
                }
            }
        },
        legend : {
            show : true
        }
    });

    // Creates APDEX table
    createTable($("#apdexTable"), {"supportsControllersDiscrimination": true, "overall": {"data": [0.9117413117963779, 500, 1500, "Total"], "isController": false}, "titles": ["Apdex", "T (Toleration threshold)", "F (Frustration threshold)", "Label"], "items": [{"data": [0.995, 500, 1500, "S2 Auth - POST /api/login"], "isController": false}, {"data": [0.8846153846153846, 500, 1500, "S4b POST /api/krs/ambil"], "isController": false}, {"data": [0.975, 500, 1500, "S3 Auth - POST /api/login"], "isController": false}, {"data": [1.0, 500, 1500, "S4 Auth - POST /api/login"], "isController": false}, {"data": [0.9215598830583221, 500, 1500, "S2 GET /api/krs (Paginasi 1 Juta)"], "isController": false}, {"data": [0.22568093385214008, 500, 1500, "S3 GET /api/laporan/top-mk"], "isController": false}, {"data": [0.9129236704326261, 500, 1500, "S1 POST /api/login"], "isController": false}, {"data": [0.9718430034129693, 500, 1500, "S4a GET /api/kelas"], "isController": false}]}, function(index, item){
        switch(index){
            case 0:
                item = item.toFixed(3);
                break;
            case 1:
            case 2:
                item = formatDuration(item);
                break;
        }
        return item;
    }, [[0, 0]], 3);

    // Create statistics table
    createTable($("#statisticsTable"), {"supportsControllersDiscrimination": true, "overall": {"data": ["Total", 32688, 83, 0.25391581008321096, 475.9199706314283, 6, 30010, 270.0, 779.0, 1542.9500000000007, 6878.480000000083, 253.56439176505268, 554.6127620690926, 103.69603082045008], "isController": false}, "titles": ["Label", "#Samples", "FAIL", "Error %", "Average", "Min", "Max", "Median", "90th pct", "95th pct", "99th pct", "Transactions/s", "Received", "Sent"], "items": [{"data": ["S2 Auth - POST /api/login", 100, 0, 0.0, 198.11, 66, 533, 158.0, 379.0, 440.4999999999999, 532.4499999999997, 3.3333333333333335, 1.1555338541666667, 0.8387369791666667], "isController": false}, {"data": ["S4b POST /api/krs/ambil", 4082, 8, 0.19598236158745713, 474.95100440960323, 12, 7887, 271.5, 757.0, 1170.6499999999992, 5590.100000000002, 34.1718638817965, 5.968709451257796, 15.617609664727304], "isController": false}, {"data": ["S3 Auth - POST /api/login", 40, 0, 0.0, 218.47500000000002, 86, 792, 170.0, 373.19999999999993, 694.4999999999986, 792.0, 1.3538211602247343, 0.48890924321397145, 0.3435122880423746], "isController": false}, {"data": ["S4 Auth - POST /api/login", 40, 0, 0.0, 215.35, 84, 471, 198.0, 376.0999999999999, 430.34999999999985, 471.0, 1.3560241372296427, 0.4979151128890094, 0.385354515560377], "isController": false}, {"data": ["S2 GET /api/krs (Paginasi 1 Juta)", 20181, 49, 0.2428026361429067, 342.36707794460204, 6, 7013, 217.0, 574.0, 819.9000000000015, 4808.970000000005, 168.4796673985457, 428.4993895862727, 70.58664483378276], "isController": false}, {"data": ["S3 GET /api/laporan/top-mk", 514, 5, 0.9727626459143969, 8521.252918287935, 42, 30010, 4867.5, 22025.0, 24741.5, 28472.800000000003, 3.997355834661897, 3.438075677081308, 1.6497629243302094], "isController": false}, {"data": ["S1 POST /api/login", 3629, 11, 0.3031138054560485, 407.16891705703995, 76, 6694, 291.0, 569.0, 841.5, 4022.0999999999103, 30.18858507124972, 11.039491888221544, 7.566919442688273], "isController": false}, {"data": ["S4a GET /api/kelas", 4102, 10, 0.24378352023403219, 198.46611409068748, 6, 5278, 135.0, 371.0, 499.8499999999999, 1223.549999999997, 34.28561876264188, 147.30999891864897, 15.703081249686566], "isController": false}]}, function(index, item){
        switch(index){
            // Errors pct
            case 3:
                item = item.toFixed(2) + '%';
                break;
            // Mean
            case 4:
            // Mean
            case 7:
            // Median
            case 8:
            // Percentile 1
            case 9:
            // Percentile 2
            case 10:
            // Percentile 3
            case 11:
            // Throughput
            case 12:
            // Kbytes/s
            case 13:
            // Sent Kbytes/s
                item = item.toFixed(2);
                break;
        }
        return item;
    }, [[0, 0]], 0, summaryTableHeader);

    // Create error table
    createTable($("#errorsTable"), {"supportsControllersDiscrimination": false, "titles": ["Type of error", "Number of errors", "% in errors", "% in all samples"], "items": [{"data": ["503/Service Unavailable", 81, 97.59036144578313, 0.24779735682819384], "isController": false}, {"data": ["Non HTTP response code: java.net.SocketTimeoutException/Non HTTP response message: Read timed out", 2, 2.4096385542168677, 0.006118453255017132], "isController": false}]}, function(index, item){
        switch(index){
            case 2:
            case 3:
                item = item.toFixed(2) + '%';
                break;
        }
        return item;
    }, [[1, 1]]);

        // Create top5 errors by sampler
    createTable($("#top5ErrorsBySamplerTable"), {"supportsControllersDiscrimination": false, "overall": {"data": ["Total", 32688, 83, "503/Service Unavailable", 81, "Non HTTP response code: java.net.SocketTimeoutException/Non HTTP response message: Read timed out", 2, "", "", "", "", "", ""], "isController": false}, "titles": ["Sample", "#Samples", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors"], "items": [{"data": [], "isController": false}, {"data": ["S4b POST /api/krs/ambil", 4082, 8, "503/Service Unavailable", 8, "", "", "", "", "", "", "", ""], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": ["S2 GET /api/krs (Paginasi 1 Juta)", 20181, 49, "503/Service Unavailable", 49, "", "", "", "", "", "", "", ""], "isController": false}, {"data": ["S3 GET /api/laporan/top-mk", 514, 5, "503/Service Unavailable", 3, "Non HTTP response code: java.net.SocketTimeoutException/Non HTTP response message: Read timed out", 2, "", "", "", "", "", ""], "isController": false}, {"data": ["S1 POST /api/login", 3629, 11, "503/Service Unavailable", 11, "", "", "", "", "", "", "", ""], "isController": false}, {"data": ["S4a GET /api/kelas", 4102, 10, "503/Service Unavailable", 10, "", "", "", "", "", "", "", ""], "isController": false}]}, function(index, item){
        return item;
    }, [[0, 0]], 0);

});
