//-------------------------------------------------------------------------------------------
//1) Define geometries
// Define maximun boundaing box of analysis
var box_Region = 
    ee.Geometry.Polygon(
        [[[-2.550903314155595, 14.605240094473366],
          [-2.550903314155595, 7.1803286863018805],
          [6.606201178031905, 7.1803286863018805],
          [6.606201178031905, 14.605240094473366]]], null, false);
// Read geometries with plantation time in 2010
// var parcels_collection = ee.FeatureCollection('users/mafmonjaraz/parcels'); This is an old version of the parcels geometries
var parcels_collection = ee.FeatureCollection('projects/ee-mafmonjaraz/assets/new_parcels_GWW');
var parcels_2010 = parcels_collection.filter(ee.Filter.eq('Date_estim', 2010));
var parcels_2010_geom = parcels_2010.geometry();

// // Print the geometry attributes if needed for exploration
// print('All Attributes:', yourFeatureCollection);
// print(filteredFeatures)
// print(geom_2010)

//-------------------------------------------------------------------------------------------
// // 2)Save geometries
// var exportParams = {
//   collection: parcels_collection,
//   description: 'parcels_collection',
//   folder: 'Great_wall',
//   fileFormat: 'SHP',
// };

// var exportParams = {
//   collection: parcels_2010,
//   description: 'parcels_2010',
//   folder: 'Great_wall',
//   fileFormat: 'SHP',
// };

// Export.table.toDrive(exportParams);
//-------------------------------------------------------------------------------------------
//3)Show geometries in map
// Display the feature collection on the map
var orangeStyle = {
  color: 'orange',
  width: 2
};

var redStyle = {
  width: 2
};

Map.addLayer(parcels_collection, {}, 'All Features');
Map.addLayer(parcels_2010.style(orangeStyle), {}, 'Filtered Features');
Map.centerObject(parcels_2010, 5); 

//-------------------------------------------------------------------------------------------
//6)Create functions for the time series analysis
//6.1)Filter images and add the and of interest
function createImageCollectionVI(scaling, period, season, images, vegetation_index, AOI, experiment_name) {
  var VI_images = images.filterBounds(box_Region) 
                        .filter(ee.Filter.calendarRange(season[0], season[1], 'month'))
                        .filterDate(period[0],period[1])
                        .select(vegetation_index);
  //addVIBandScaled is created because .divide(10000) removes metadata from the images, 
  //adding a scaled band to the original images keeps metadata for the trend analysis
  function addVIBandScaled(image){
        var bands_for_expressions =  {'VI' : image.select(vegetation_index)};
        var VI = image.expression('VI/' + scaling,bands_for_expressions)
                            .rename(vegetation_index+'_scaled');
        return image.addBands(VI).clip(AOI);
  }
  var VI_images_processed = VI_images.map(addVIBandScaled).select(vegetation_index+'_scaled');
  //Visualization of the mean values along the time series
  //var VI_visualization = {"opacity":1, "bands":vegetation_index+'_scaled', "min":-0.1, "max":0.5, "palette":["white","green"]};
  //Map.addLayer(VI_images_processed.mean(), VI_visualization, vegetation_index+'_scaled');
  //Map.addLayer(VI_images_processed, {}, experiment_name + '_' + vegetation_index+'_scaled');
  return VI_images_processed;
}

//6.2a)Create monthly composite 
//Code taken from the below link:
//https://medium.com/@moraesd90/creating-monthly-ndvi-composites-sentinel-2-on-google-earth-engine-a5c2d49bc9ca
function monthlyComposite(period, images){
    var date_start = ee.Date(period[0]);
    var date_end   = ee.Date(period[1]);
    var months = ee.List.sequence(1, 12);
    var years  = ee.List.sequence(date_start.advance(0,"year").get("year"),
                                  date_end.get("year"));
    
    var composite = years.map(function (y) {
                return ee.ImageCollection.fromImages(months.map(function (m) {
                return images.filter(ee.Filter.calendarRange(y,y,'year'))
                                                     .filter(ee.Filter.calendarRange(m,m,'month'))
                                                     .mean()
                                                     .set('month',m, 'year',y);
        }));
    });
    
    function decomposeList(l) {
      return ee.ImageCollection(l).toList(12);
    }
    
    function renameImages(image) {
          var img = ee.Image(image);
          var value        = ee.Number(img.get('year')).format('%04d')
                             .cat('_').cat(ee.Number(img.get('month')).format('%02d'));
          var date_string  =  ee.Number(img.get('year')).format('%04d')
                             .cat('-').cat(ee.Number(img.get('month')).format('%02d')).cat('-01');
          var date_object   = ee.Date(date_string).millis();
          var img_with_time = img.set('system:time_start', date_object)
                                 .set('system:index', value, 'system:id',value);
          return  ee.Image(img_with_time);
    }
    var list_imgs             = composite.map(decomposeList).flatten();
    var list_imgs_renamed     = list_imgs.map(renameImages);
    var decomposed_collection = ee.ImageCollection(list_imgs_renamed);
    print(decomposed_collection)
    return decomposed_collection;
}

//6.2b)Create annual composite
//https://gis.stackexchange.com/questions/342719/filter-imagecollection-by-year-and-create-one-mean-image-for-each-year
function annualComposite(period, images){
    var date_start = ee.Date(period[0]);
    var date_end   = ee.Date(period[1]);
    var years  = ee.List.sequence(date_start.advance(0,"year").get("year"),
                                  date_end.get("year"));
  
    var composite = ee.ImageCollection.fromImages(
        years.map(function(y){
          return images
            .filter(ee.Filter.calendarRange(y, y, 'year'))
            .mean()
            .set('year', y);
        })
      );
    
    function renameImages(image) {
            var img          = ee.Image(image);
            var value        =  ee.Number(img.get('year')).format('%04d');
            var date_string  =  ee.Number(img.get('year')).format('%04d')
                               .cat('-').cat('01-01');
            var date_object   = ee.Date(date_string).millis();
            var img_with_time = img.set('system:time_start', date_object)
                                   .set('system:index', value)
                                   .set('system:id',value);
            return  ee.Image(img_with_time);
    }
    var composite_with_time     = composite.map(renameImages);
    print(composite_with_time );
    return composite_with_time;
}

//6.2c)Create annual composite
//Code taken from the below link:
//https://developers.google.com/earth-engine/apidocs/ee-imagecollection-fromimages
//The function is not currently working and was replaced by the function 7.2c
function annualCompositeDeprecated(period, images){
  var imageCol = images
      .filterDate(period[0], period[1])
      .map(function(img) {return img.set('year', img.date().get('year'))});

  var distinctYearCol = imageCol.distinct('year');
  var joinedCol = ee.Join.saveAll('img_list').apply({
    primary: distinctYearCol,
    secondary: imageCol,
    condition: ee.Filter.equals({'leftField': 'year', 'rightField': 'year'})
  });
  var annualVIMean = joinedCol.map(function(img) {
    return ee.ImageCollection.fromImages(img.get('img_list')).mean()
      .copyProperties(img, ['year']);
  });
  function renameImages(image) {
          var img          = ee.Image(image);
          var value        =  ee.Number(img.get('year')).format('%04d');
          var date_string  =  ee.Number(img.get('year')).format('%04d')
                            .cat('-').cat('01-01');
          var date_object   = ee.Date(date_string).millis();
          var img_with_time = img.set('system:time_start', date_object)
                                .set('system:index', value)
                                .set('system:id',value);
          return  ee.Image(img_with_time);
  }
  var annualVIMean_with_time    = annualVIMean.map(renameImages);
  print(annualVIMean_with_time)
  return annualVIMean_with_time;
}

//6.3) Create Chart time series
function createChartVI(images, vegetation_index, AOI, experiment_name) {
  //Create Chart
  var chartSeries = ui.Chart.image.series({
                    imageCollection: images,
                    region: AOI,
                    reducer: ee.Reducer.mean(),
                    scale: 1000,
                    xProperty: 'system:time_start'
                    })
                    .setSeriesNames([vegetation_index + '_scaled'])
                    .setOptions({
                      title: experiment_name + '. Mean regional value',
                      hAxis: {title: 'Date', titleTextStyle: {italic: false, bold: true}},
                      vAxis: {title: vegetation_index,titleTextStyle: {italic: false, bold: true},
                              minValue:0,
                              maxValue:0.7  
                              },
                      lineWidth: 5,
                      colors: ['e37d05'],
                      curveType: 'function'
                    });
  return print(chartSeries);
}

//6.4) Create multiple chart time series
function createMultipleChartVI(images, vegetation_index, AOIs, experiment_name, column) {
  var chartRegion = ui.Chart.image.seriesByRegion({
                    imageCollection: images,
                    band: vegetation_index + '_scaled',
                    regions: AOIs,
                    reducer: ee.Reducer.mean(),
                    scale: 1000,
                    seriesProperty: 'name',
                    xProperty: 'system:time_start'
                    })
                    .setChartType('ColumnChart')
                    .setOptions({
                      title: experiment_name + '. Mean regional value',
                      hAxis: {title: 'Date', titleTextStyle: {italic: false, bold: true}},
                      vAxis: {title: vegetation_index, titleTextStyle: {italic: false, bold: true},
                      minValue:0,
                      maxValue:0.7  
                      },
                      lineWidth: 100,
                      bar: {groupWidth: '300%'},
                      colors: ['brown','red' ,'e37d05','f0af07', '0f8755', '76b349','39a8a7','9c4f97'],
                    });
  return print(chartRegion);
}

//-------------------------------------------------------------------------------------------
//8) Run code function
function runcodeDeprecated(monthly,annual,scaling,plotting,experiment_name,period,season,images,vegetation_index, AOI, significance){
  //Make composite images before scaling and creating seasonal composites
  if(monthly){
    var Images_composite  = monthlyComposite(period,images); 
  }
  else if(annual){
    var Images_composite  = annualComposite(period,images); 
  }
  else{
    var Images_composite  = images;
  }
  var Images_composites   = createImageCollectionVI(scaling,period,season,Images_composite,vegetation_index, AOI,experiment_name);
  
  //Plotting time series
  if(plotting){
    var Chart_Series    = createChartVI(Images_composites,vegetation_index, AOI,experiment_name);
    var Chart_Regional  = createMultipleChartVI(Images_composites,vegetation_index, AOI,experiment_name);
  } 
  
  //Statistical analysis. Slope and significance of slope
  var linearfit         = createSlopeOffset(Images_composites, vegetation_index,experiment_name);
  var joinedImages        = createJoinedImage(Images_composite);
  var Kendaltrendanalysis = createMannKendalltrendtest(joinedImages,experiment_name);
  var sensslopetrendanalysis      = createsensslopetrendtest(joinedImages, experiment_name);
  var sensInterceptTrendanalysis  = createsensInterceptTrendtest(Images_composite,sensslopetrendanalysis,experiment_name);
  var kendallVarianceanalysis     = computekendallVariance(joinedImages,Images_composite,experiment_name);
  var statisticalSignificance     = computekendallStatisticalSignificance(Kendaltrendanalysis, kendallVarianceanalysis, experiment_name, significance);
}
  
function runcode(composite,scaling,plotting,experiment_name,period,season,images,vegetation_index, AOI, significance){
  //Scaling and creating seasonal composites before creating monthly compistes
  var ImageCollection            = createImageCollectionVI(scaling,period,season,images,vegetation_index, AOI,experiment_name);
  
  if(composite==='monthly'){
    var Images_composite  = monthlyComposite(period,ImageCollection); 
  } 
  else if(composite==='annual'){
    var Images_composite  = annualComposite(period,ImageCollection); 
  }
  else{
    var Images_composite  = ImageCollection;
  }
  
  //Plotting time series
  if(plotting==='plotting'){
    var Chart_Series      = createChartVI(Images_composite,vegetation_index, AOI,experiment_name);
    var Chart_Regional    = createMultipleChartVI(Images_composite,vegetation_index, AOI,experiment_name);
  }  
  
}

//-------------------------------------------------------------------------------------------
//9)Define the variables
//Satellite images
//Dataset Provider: NASA LP DAAC at the USGS EROS Center
//MOD13A2 provides NDVI and EVI at 1 km resolution
//MYD13Q1 provides NDVI and EVI at 250 m resolution
//CHIRPS/DAILY provides daily data of precipitation
var imageCollectionmodis      =  ee.ImageCollection('MODIS/061/MOD13A2');
var imageCollectionchirps     =  ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY');
var imageCollectionmodis_250m =  ee.ImageCollection('MODIS/061/MOD13Q1');

var vegetation_index_NDVI     = 'NDVI';
var vegetation_index_EVI      = 'EVI';
var Precipitation             = 'precipitation';

//9)Define the scale factor of the variables. Check the metadata to correctly scale the values           
var modis_scale       = '10000'
var chirps_scale      = '1'

//-------------------------------------------------------------------------------------------
//10) Define Experiments
//10.1)Define global parameters
//10.1.1)Define period of analysis
//Dataset Availability:2000-02-18T00:00:00Z–2022-11-01T00:00:00
//All the sites began their first plantings in 2008/2009. *Mario: How many years does it require the vegetation to adapt?
//Except Koyli Alpha base and protected area, which started in 2015.
//.filter(ee.Filter.calendarRange(2000, 2009, 'year')) can also implemented to easily indicate years rather than dates.
var full_period               = ['2010-01-01', '2024-12-31'];

//10.1.2)Define the season
var full_season     = [1,12];

//10.1.3)Define other function variables
var significance     = 0.05
var composite        ='monthly'
var plotting         ='plotting'

//10.2)Define the experiment specific parameters
//10.2.0)Final analysis
var scaling          = modis_scale;
var AOI              = [parcels_collection];
var experiment_name  = ['NDVI. All parcel. January-December. 2000-2024'];
var arrayLength      = AOI.length;
var periodloop       = full_period;
var seasonloop       = full_season;
var viloop           = vegetation_index_NDVI;
var collection       = imageCollectionmodis_250m;

var scaling          = chirps_scale;
var AOI              = [parcels_collection];
var experiment_name  = ['Precipitation. All parcel. January-December. 2000-2024'];
var arrayLength      = AOI.length;
var periodloop       = full_period;
var seasonloop       = full_season;
var viloop           = Precipitation;
var collection       = imageCollectionchirps;

// 11)Apply the run function over the geometries
// The loop is needed only if the AOI are just some regions

for (var i = 0; i < arrayLength; i++) {
    var Experiment = runcode(composite,scaling,plotting,experiment_name[i],periodloop,seasonloop,collection,viloop,AOI[i],significance);
}