// Difficulty: Medium

package arrays;

public class LC75_SortColors {
    static class Solution {
        public void sortColors(int[] nums) {
            int start=0, middle=0, end=nums.length-1;
            int temp;
            while(middle<=end){
                if(nums[middle]==2){
                    temp=nums[end];
                    nums[end]=nums[middle];
                    nums[middle]=temp;
                    end--;
                }
                else if(nums[middle]==1){
                    middle++;
                }
                else if(nums[middle]==0){
                    temp=nums[start];
                    nums[start]=nums[middle];
                    nums[middle]=temp;
                    start++;
                    middle++;
                }
            }
        }
    }

    static void main() {
        Solution obj = new Solution();
        int[] nums = {2,0,1};
        obj.sortColors(nums);
        for(int num : nums) System.out.println(num);

    }
}
